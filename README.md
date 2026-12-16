# Cat Companion · 数字猫咪

独立的猫咪 3D 展示网站。使用 React、Three.js 和 Vite，不依赖摸鱼网站、账号或数据库。

网站：https://yty25.github.io/cat-companion/

手机可拖动旋转、双指缩放。“看脸”将视角移到鼻梁，可直接对照眼罩、鼻尖和胡须。网页支持重置视角、键盘方向键和轻微呼吸效果。WebGL 加载失败时显示同一模型的 Blender 渲染图。

## 本地运行

```sh
npm ci
npm run dev
npm run build
```

Vite 基础路径为 `/cat-companion/`，本地开发请打开输出地址下的这个路径。

## 第四十二版 · 蓝灰虹膜与鼻梁白斑

[完整模型](https://yty25.github.io/cat-companion/?v=42) · [近看眼神](https://yty25.github.io/cat-companion/?v=42&view=face&track=1) · [放大比较正面与仰视](https://yty25.github.io/cat-companion/studies/prism42/) · [Blender 工程](https://github.com/yty25/cat-companion/releases/tag/prism42) · [文件校验值](source/prism42/SHA256SUMS)

这一版分别调整双眼的蓝灰色纹理、瞳孔边缘和外侧亮弧，保留双眼追视、明暗响应与看近处。鼻梁白毛过渡到深色眼罩时，两边的小黑钩略有不同。正面和抬头两个机位均可放大查看。网页使用实时光照，反光和毛发边缘与 Blender 实渲有所差异。

默认 3D 页面载入 34 个网格、304,440 个三角面和全部 546,291 根毛发。全量毛发控制点、半径、眼睑位移和光照继续沿用原数据。加载时逐根替换 1,845 处毛色，新增毛色文件共 29,520 字节。还原后的毛发缓冲区与本版完整导出逐字节一致。[导出说明](source/prism42/export/README.md)和[核验记录](source/prism42/export/compatibility.json)列出了共用范围。轻量版保留第 40 版简化资源。

### 重建第 42 版

在仓库根目录放入[第 41 版发布页](https://github.com/yty25/cat-companion/releases/tag/lumen41)的两份工程。使用 Blender 4.5.17 LTS 执行下面的命令。新工程会保存到 source/prism42。再次保存工程可能改变文件哈希，重新构建时可按贴图、控制点、权重和关键姿势逐项核对。

```sh
blender -b --factory-startup --disable-autoexec companion-lumen41.blend --python-exit-code 1 -P source/prism42/build.py
blender -b --factory-startup --disable-autoexec companion-ceiling41.blend --python-exit-code 1 -P source/prism42/build.py
blender -b --factory-startup --disable-autoexec source/prism42/companion-prism42.blend --python-exit-code 1 -P source/prism42/tracking.py
blender -b --factory-startup --disable-autoexec source/prism42/companion-ceiling42.blend --python-exit-code 1 -P source/prism42/tracking.py
```

## 第四十一版 · 双眼追视与仰视灯光

[移动鼠标或轻点画面试试追视](https://yty25.github.io/cat-companion/?v=41&view=face&track=1) · [滑动对比仰视实渲](https://yty25.github.io/cat-companion/studies/lumen41/) · [两份 Blender 工程](https://github.com/yty25/cat-companion/releases/tag/lumen41) · [文件校验值](source/lumen41/SHA256SUMS)

打开完整模型后可选择「追视」。移动鼠标或轻点触屏改变注视点，勾选「看近处」会缩短目标距离。按 Esc、再点一次「追视」或选择固定方向均可退出。默认首页保持手动视线，轻量版保留原有方向预设。第 41 版直接复用已核验的第 40 版完整网格、全部曲线和眼睑位移。

在 Blender 中选中 `Gaze Target`，按 G 移动。它的自定义属性 `Follow` 可打关键帧。设为 0 使用原来的手动控制，设为 1 让双眼注视同一个世界坐标。中间值混合两种控制。中性母版默认 0，仰视工程默认 1。仰视工程使用两条共享的天花板反光面，保留 30 根试摆骨骼。网页采用屏幕选点，灯带反射见仰视工程及实渲。

- 追视按两眼相对目标的方向分别移动虹膜纹理。目标过近或移到脑后时淡回手动控制。眼动范围有限，不会带动头部。完整眨眼与全身动画绑定尚未完成。
- 重新打开工程后检查了[中性母版](source/lumen41/tracking-lumen.json)和[仰视试摆](source/lumen41/tracking-ceiling.json)的驱动与坐标，其中有 15 个转头姿势。保留第 40 版体型、毛发和形态键。

### 重建第 41 版

把[第 40 版母版](https://github.com/yty25/cat-companion/releases/download/window40/companion-window40.blend)放在仓库根目录。保留仓库中的 `source/window40`。在 Blender 4.5.17 LTS 下从仓库根目录分别执行以下命令，生成文件写入 `source/lumen41`。仰视版会在临时目录中重建上一版的抬头姿势。

```sh
blender -b --factory-startup --disable-autoexec companion-window40.blend --python-exit-code 1 -P source/lumen41/build.py
POSE=ceiling blender -b --factory-startup --disable-autoexec companion-window40.blend --python-exit-code 1 -P source/lumen41/build.py
blender -b --factory-startup --disable-autoexec source/lumen41/companion-ceiling41.blend --python-exit-code 1 -P source/lumen41/tracking.py
```

## 第四十版 · 完整模型与窗光

[旋转看脸](https://yty25.github.io/cat-companion/?view=face&v=40) · [全身](https://yty25.github.io/cat-companion/?v=40) · [同机位对比第 39、40 版](https://yty25.github.io/cat-companion/studies/window40/) · [下载 Blender 工程](https://github.com/yty25/cat-companion/releases/tag/window40) · [文件校验值](source/window40/SHA256SUMS)

首页和“看脸”默认加载完整模型，初次请求模型数据约 76 MB。拖动可以转到侧脸，双指张开能看清耳毛和胡须。为减少持续耗电，完整版初始关闭轻微呼吸，可在控制区打开。流量或显存有限时，可手动[切换轻量版](https://yty25.github.io/cat-companion/?v=40&quality=lite)。

- [全部 34 件网格](source/window40/mesh40/README.md)含二级细分的皮肤和双耳，以及独立的角膜。共 304,440 个三角面，内嵌 12 张贴图。
- [全部 546,291 根毛发](source/window40/web40/README.md)包含双耳绒毛，保留所有 2,731,455 个控制点及各点半径。放松眼睑时有 32,955 根毛发随之移动。单独打开网格 GLB 看不到毛发。
- Blender 场景调低了角膜反射的窗光，调整日光下瞳孔亮度和虹膜下缘的蓝灰色。网页实时绘制毛发和眼部反光，阴影、透光和发丝边缘与 Cycles 渲染有差别。
- 两份 Blender 工程都保持站姿。中性母版保留形态键、权重与可编辑毛发。放松表情工程带 30 根试摆骨骼。全身动画绑定与完整眨眼仍在制作中。

### 重建第 40 版

将[第 39 版中性母版](https://github.com/yty25/cat-companion/releases/download/silvertip39/companion-silvertip39.blend)放在仓库根目录，使用 Blender 4.5.17 LTS 生成两份工程。

```sh
blender -b --factory-startup --disable-autoexec companion-silvertip39.blend --python-exit-code 1 -P source/window40/build.py
cd source/window40
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-window40.blend --python-exit-code 1 -P rest.py
```

如需逐字节复核网站资源，请把发布的[第 40 版母版](https://github.com/yty25/cat-companion/releases/download/window40/companion-window40.blend)也放到仓库根目录，保留两个版本的原始文件名。从根目录执行以下命令，最后一步使用 NumPy 和 SciPy。

```sh
BLENDER=blender python3 source/window40/web40/build.py
blender -b --factory-startup --disable-autoexec -t 3 companion-window40.blend --python-exit-code 1 -P source/window40/mesh40/build.py
python3 source/window40/lighting.py source/window40/web40 source/window40/full
```

完整版使用 `mesh40` 下的 `-full.glb`、`web40` 下的 `-fur.bin` 和 `full` 下的 `-motion.bin` 与 `-light.bin`。可将它们逐个与 `public/models/` 中的同名文件比较。

## 第三十九版 · 脸颊与围脖

[拖动对照第 38、39 版](https://yty25.github.io/cat-companion/studies/silvertip39/) · [下巴特写](https://yty25.github.io/cat-companion/studies/silvertip39/?angle=ruff&focus=chin#compare) · [旋转看脸](https://yty25.github.io/cat-companion/?view=face&v=39) · [下载 Blender 工程](https://github.com/yty25/cat-companion/releases/tag/silvertip39) · [文件校验值](source/silvertip39/SHA256SUMS)

第 39 版让颊毛顺着下颌向两侧分开，收短部分胸毛，露出更多棕色肩毛。正面、围脖和放松表情都能在相同的机位和光线下与第 38 版对照。两份工程都保留站姿，放松表情工程含 30 根试摆骨骼。[可旋转版本](source/silvertip39/web39/README.md)用 36,600 张透明毛片，近看细毛请以 Blender 渲染为准。

- [重新梳理](source/silvertip39/gather.py)涉及主毛层 509,091 根毛中的 50,748 根。毛尖位移的中位数为 4.94 毫米。根部和第二个控制点都没移动，毛色、皮肤和权重保持原样。
- [头颈试摆](source/silvertip39/distance39.json)在 81 个姿势中检查改动毛束及 667 根眼角短毛与皮肤的距离，并检查主毛层的自由段与眼部表面。[放松](source/silvertip39/companion-rest39-groom.json)与[仰头](source/silvertip39/companion-ceiling39-groom.json)场景也单独检测改动毛束。取样不含毛根至第二个控制点的首段、毛发半径和连续运动。
- 母版还没有全身动画绑定。眼睑支持部分放松，完整眨眼尚待制作。

### 重建第 39 版

将[第 38 版中性母版](https://github.com/yty25/cat-companion/releases/download/helix38/companion-helix38.blend)放到仓库根目录。以下命令适用于 Blender 4.5.17 LTS，生成的两份工程位于 `source/silvertip39/`。打开后按 F12 可看完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-helix38.blend --python-exit-code 1 -P source/silvertip39/build.py
cd source/silvertip39
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-silvertip39.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest39.blend --python-exit-code 1 -P rest-check.py -P guards.py
```

## 第三十八版 · 耳廓与脸纹

[旋转看脸](https://yty25.github.io/cat-companion/?view=face&v=38) · [与第 37 版同机位对照](https://yty25.github.io/cat-companion/studies/helix38/) · [放松表情](https://yty25.github.io/cat-companion/studies/helix38/?angle=rest#compare) · [Blender 工程](https://github.com/yty25/cat-companion/releases/tag/helix38) · [文件校验值](source/helix38/SHA256SUMS)

正面和斜侧沿用上一版的灯光、姿势和机位。放松场景也调整了两耳的朝向。[网页轻量版](source/helix38/web38/README.md)用 36,600 束透明毛片和实时眼睛材质，细节请看 Blender 渲染。[旧版可旋转模型](https://yty25.github.io/cat-companion/?view=face&v=33)仍可单独打开。

- [耳廓](source/helix38/helix38.py)的两侧弧度和高度分别调整，按原有表面坐标重定位耳毛。耳尖沿竖直方向降低约 2.16 与 3.57 毫米。保留皮肤、权重和耳根下方的网格。
- [脸纹](source/helix38/dye.py)沿额心与颧部的毛束调整了 8,197 根毛的颜色。主毛层 509,091 根毛的位置和长度保持不变。
- [耳朵试摆](source/helix38/companion-helix38-ears.json)检查初始状态、九组独立旋转及回正，另查[放松](source/helix38/companion-rest38-ears.json)和[抬头](source/helix38/companion-ceiling38-ears.json)。[81 组头颈试摆](source/helix38/distance38.json)沿用上版 667 根眼角短毛的皮肤距离复核和全主毛层自由段对眼部的检测。取样不含首段、发丝半径或连续运动。
- 两份工程皆为站姿，放松工程附 30 根试摆骨骼，完整眨眼与动画绑定仍需制作。

### 重建第 38 版

将[第 37 版中性母版](https://github.com/yty25/cat-companion/releases/download/glint37/companion-glint37.blend)放在仓库根目录。以下命令在 Blender 4.5.17 LTS 中验证，结果写入 `source/helix38/`。按 F12 渲染完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-glint37.blend --python-exit-code 1 -P source/helix38/build.py
cd source/helix38
blender -b --factory-startup --disable-autoexec companion-helix38.blend --python-exit-code 1 -P ears_check.py
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-helix38.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest38.blend --python-exit-code 1 -P rest-check.py -P tear_check.py -P lids.py -P ears_check.py
```

## 第三十七版 · 泪线与虹膜

[正面窗光](https://yty25.github.io/cat-companion/studies/glint37/) · [窗光侧移](https://yty25.github.io/cat-companion/studies/glint37/?angle=shift&focus=right#compare) · [放松表情](https://yty25.github.io/cat-companion/studies/glint37/rest.webp) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/glint37/companion-glint37.blend) · [放松表情工程](https://github.com/yty25/cat-companion/releases/download/glint37/companion-rest37.blend) · [校验值](source/glint37/SHA256SUMS)

用滑杆对比第 36、37 版的窗框反光和虹膜下缘。每组两版的机位、姿势和照明相同。可旋转的[轻量模型](https://yty25.github.io/cat-companion/?view=face&v=33)仍为第 33 版。

- 角膜反射加入近处窗帘的遮挡，两眼共用同一套光源。蓝灰色虹膜下方的亮弧随瞳孔缩放。[眼部材质](source/glint37/glint.py)
- 两侧泪线各由 125 个截面组成，每个截面 10 个点。每眼 4 个相对形态键跟随同侧的 `Relax`。在 19 组开合设置下检查截面与眼睑及角膜的接触。[站姿检查](source/glint37/companion-glint37-tear.json) · [放松工程检查](source/glint37/companion-rest37-tear.json)
- [梳理眼角短毛](source/glint37/fringe.py)时固定了毛根。对 667 根调整过的毛做皮肤距离和线段检查。对主毛层全部 509,091 根毛的自由段，用外包框排除远处线段，再查与眼球、角膜及泪线的相交。[81 个头颈样本](source/glint37/distance37.json) · [8 个姿势](source/glint37/angles.json) · [眼睑反向开合](source/glint37/companion-glint37-lid-check.json)

取样不含首段、发丝半径或发丝之间的碰撞。两份工程都保留站姿，放松工程带临时试摆骨骼。仍需制作完整眨眼并验证连续动作。

### 重建第 37 版

把[第 36 版站姿工程](https://github.com/yty25/cat-companion/releases/download/willow36/companion-willow36.blend)放在仓库根目录。以下命令使用 Blender 4.5.17 LTS，工程和检查结果写入 `source/glint37/`。打开工程后按 F12 渲染完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-willow36.blend --python-exit-code 1 -P source/glint37/build.py
cd source/glint37
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-glint37.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest37.blend --python-exit-code 1 -P rest-check.py -P tear_check.py -P lids.py
```

## 第三十六版 · 眉弓与脸颊

[同机位对照](https://yty25.github.io/cat-companion/studies/willow36/) · [斜侧脸颊](https://yty25.github.io/cat-companion/studies/willow36/?angle=cheeks&focus=main#compare) · [放松表情](https://yty25.github.io/cat-companion/studies/willow36/rest.webp) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/willow36/companion-willow36.blend) · [放松表情工程](https://github.com/yty25/cat-companion/releases/download/willow36/companion-rest36.blend) · [校验值](source/willow36/SHA256SUMS)

柔光下看眼睛上方的短毛，斜侧看眼尾深色斑块怎样过渡到白色胡须垫。三组微距用相同机位、光线和眼部控制值对比第 35、36 版。可旋转的[轻量模型](https://yty25.github.io/cat-companion/?view=face&v=33)仍为第 33 版。

重新梳理 21,361 根毛，调整了 35,894 根毛的颜色，两组有重叠。毛根与紧邻毛根的控制点、皮肤、权重和形态键都保持原状。眉弓中段选取的 4,174 根毛，在正面投影里从根到尖的上扬角度中位数由约 38° 降到 18°。[梳理记录](source/willow36/sweep.json) · [毛流与染色](source/willow36/willow.py)

[81 个试摆样本](source/willow36/distance36.json)、[六个机位](source/willow36/angles.json)及[独立放松工程](source/willow36/rest-free.json)中，对改变走向的毛检查皮肤距离，并用自由控制点之间的直线段检查皮肤、眼球和角膜。[试摆线段结果](source/willow36/passages.json) · [特写线段结果](source/willow36/through.json)。不涵盖发丝半径、贴近毛根的首段、毛发间碰撞和连续动作。

本次也更新了第 34、35 版的六机位检查工具。脸部各网格随头部一起转动，加入眼球、角膜和口鼻随动检查。用原工程重新测试，六个机位的结果均未发现所测线段相交。放松工程使用站姿和 30 根临时骨骼，仍需正式动作绑定与完整眨眼。

### 复现第 36 版

将[第 35 版母版](https://github.com/yty25/cat-companion/releases/download/mist35/companion-mist35.blend)放在仓库根目录，用 Blender 4.5.17 LTS 运行下面的命令。新工程保存在 `source/willow36/`，打开后按 F12 可渲染毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-mist35.blend --python-exit-code 1 -P source/willow36/build.py
cd source/willow36
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-willow36.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest36.blend --python-exit-code 1 -P rest-check.py -P rest-free.py
```

## 第三十五版 · 眼神和额心白纹

[正面和暖灯下的双眼](https://yty25.github.io/cat-companion/studies/mist35/) · [额心白纹](https://yty25.github.io/cat-companion/studies/mist35/?angle=crest#compare) · [放松表情](https://yty25.github.io/cat-companion/studies/mist35/rest.webp) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/mist35/companion-mist35.blend) · [放松表情工程](https://github.com/yty25/cat-companion/releases/download/mist35/companion-rest35.blend) · [校验值](source/mist35/SHA256SUMS)

白纹收短，尖端仍有小分叉。重新梳理 6,666 根额头和眼角短毛，并调整了 2,934 根毛发的颜色。皮肤网格、毛根、权重和形态键保持不变。眼部材质调整了中等光线下的瞳孔大小、窗影和蓝灰色虹膜的明暗。[毛发改动](source/mist35/sweep.json) · [眼部材质](source/mist35/drift.py)

微距配对图用同一机位和光线拍摄两版模型。双眼微距使用相同的日光控制值 0.14，暖光微距使用 −0.24。正面与斜侧肖像另按明亮环境设置瞳孔。可旋转的[网页轻量模型](https://yty25.github.io/cat-companion/?view=face&v=33)仍为第 33 版。

对改变走向的细毛逐根采样，[81 个常规姿态](source/mist35/distance35.json)、[六个特写](source/mist35/angles.json)和[放松表情](source/mist35/rest-free.json)中均未检出采样点进入皮肤。另检查了[常规姿态](source/mist35/passages.json)和[六个特写](source/mist35/through.json)中的毛发自由段与眼球、角膜及皮肤的相交情况。测试不含毛根首段、曲线半径、毛发间碰撞和连续动作。放松表情沿用站姿和 30 根临时骨骼，正式绑定与完整眨眼待制作。

### 复现第 35 版

下载[第 34 版母版](https://github.com/yty25/cat-companion/releases/download/rose34/companion-rose34.blend)到仓库根目录，在干净副本中用 Blender 4.5.17 LTS 运行。两份新工程会保存在 `source/mist35/`。打开后按 F12 渲染完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-rose34.blend --python-exit-code 1 -P source/mist35/build.py
cd source/mist35
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-mist35.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest35.blend --python-exit-code 1 -P rest-check.py -P rest-free.py
```

## 第三十四版 · 鼻尖、胡须垫与放松的眼神

[三组同机位微距对照与三张肖像](https://yty25.github.io/cat-companion/studies/rose34/) · [放松表情大图](https://yty25.github.io/cat-companion/studies/rose34/rest.webp) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/rose34/companion-rose34.blend) · [放松表情工程](https://github.com/yty25/cat-companion/releases/download/rose34/companion-rest34.blend) · [文件校验](source/rose34/SHA256SUMS)

放大看鼻尖中央的浅沟、两侧弧度与白色胡须垫下缘。鼻头有 1,997 个顶点发生移动，最大位移约 0.275 毫米。上唇 6,911 根短毛重新梳理，毛尖位移中位数约 0.91 毫米。[改动记录](source/rose34/sweep.json)

[81 个常规姿态](source/rose34/distance34.json)与[六个特写姿态](source/rose34/angles.json)中，改动短毛的自由控制点与段中点均未检出穿入皮肤。六个特写还逐段检查了与皮肤、鼻头、鼻孔和唇线的[相交情况](source/rose34/through.json)。检查范围不含毛根首段、毛发半径、毛发间碰撞或连续动作。

[放松表情](source/rose34/rest-check.json)单独调整头部倾角、耳朵与眼睑。身体仍为站姿，30 根临时骨骼用于试摆。正式绑定和完整眨眼仍待制作。微距差别请看 Blender 渲染，[可旋转模型](https://yty25.github.io/cat-companion/?view=face&v=33)保留第 33 版。

### 复现第 34 版

把[第 33 版站姿母版](https://github.com/yty25/cat-companion/releases/download/glass33/companion-glass33.blend)放在仓库根目录，用 Blender 4.5.17 LTS 在干净副本中依次运行。两份新工程会保存在 `source/rose34/`。打开后按 F12 渲染完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-glass33.blend --python-exit-code 1 -P source/rose34/build.py
cd source/rose34
SAVE=1 NO_RENDER=1 blender -b --factory-startup --disable-autoexec companion-rose34.blend --python-exit-code 1 -P rest.py
blender -b --factory-startup --disable-autoexec companion-rest34.blend --python-exit-code 1 -P rest-check.py
```

## 第三十三版 · 仰头时的眼神、眉须与白围脖

[转动看脸](https://yty25.github.io/cat-companion/?view=face&v=33) · [放大仰头的双眼](https://yty25.github.io/cat-companion/studies/glass33/?angle=ceiling&version=split&detail=eyes#compare) · [放大眉须](https://yty25.github.io/cat-companion/studies/glass33/?angle=front&version=split&detail=tuftL#compare) · [八组同机位对照](https://yty25.github.io/cat-companion/studies/glass33/) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/glass33/companion-glass33.blend) · [仰头场景](https://github.com/yty25/cat-companion/releases/download/glass33/companion-ceiling33.blend) · [文件校验](source/glass33/SHA256SUMS)

这次重点看仰头时两眼的明暗差。蓝灰色虹膜的外缘渐深，纹理跟随视线，灯影随光源移动。固定相机和视线，将主灯从左向右移动 36 厘米，两眼高光中心在 920 像素宽的渲染图中分别移动约 3.64 和 3.76 像素。[光源试验记录](source/glass33/light-travel.json)

[眉须和胸毛](source/glass33/sweep.json)沿用第 32 版毛根。67 根眉须分束向外弯，9,233 根眉弓短绒变浅。胸前 33,569 根长毛的末端分成不等长的细束，其中三根单独调整了靠近前腿的弯度。脸部网格、形态键和权重保持不变。[网页模型](source/glass33/web33/README.md)用轻量毛片和实时眼部材质近似 Blender 渲染。可在网址末尾加 `?view=face&v=32` 打开上一版。

对改变走向的 33,636 根毛发各取七个点，覆盖[81 个常规姿态](source/glass33/distance33.json)和[六个特写姿态](source/glass33/angles.json)。采样点没有进入皮肤，最小间距约 0.081 毫米。测试不覆盖毛根第一段、全部连续曲线和毛发间碰撞。仰头工程的 30 根临时骨骼用于试摆。正式绑定、连续动作和完整眨眼仍待制作。

### 复现第 33 版

将[第 32 版站姿母版](https://github.com/yty25/cat-companion/releases/download/lace32/companion-lace32.blend)放到仓库根目录，在干净副本中用 Blender 4.5.17 LTS 运行。生成的工程及检查数据写入 `source/glass33/`。在 Blender 中按 F12 查看完整毛发。

```sh
blender -b --factory-startup --disable-autoexec companion-lace32.blend --python-exit-code 1 -P source/glass33/build.py
cd source/glass33
SAVE=1 blender -b --factory-startup --disable-autoexec companion-glass33.blend --python-exit-code 1 -P room.py
blender -b --factory-startup --disable-autoexec companion-glass33.blend --python-exit-code 1 -P verify_angles.py
for part in 0 1 2 3; do
  PART=$part blender -b --factory-startup --disable-autoexec companion-glass33.blend --python-exit-code 1 -P validate.py >"final-$part.log"
done
python3 collect.py
```

## 第三十二版 · 眉毛、白纹和耳根

[转动看脸](https://yty25.github.io/cat-companion/?view=face&v=32) · [同机位放大眉心](https://yty25.github.io/cat-companion/studies/lace32/?angle=front&version=split&detail=blaze#compare) · [八组渲染对照](https://yty25.github.io/cat-companion/studies/lace32/) · [站姿母版](https://github.com/yty25/cat-companion/releases/download/lace32/companion-lace32.blend) · [校验文件](https://github.com/yty25/cat-companion/releases/download/lace32/SHA256SUMS)

眉毛沿眼尾向上分束，耳根下方露出深色短毛。额头白纹有两处高低不同的毛尖，眼罩外缘更深，白色胡须垫上补了顺着胡须生长方向的细纹。保留第 31 版的眼距、鼻梁、下颌和蒙皮权重。打开 Blender 工程按 F12，可查看完整毛发。

[本次梳毛](source/lace32/sweep.json)改变了 36,056 根毛发的走向和 79,782 根的颜色，两个范围有重叠。试摆中进一步修正了 1,284 根毛发。对改变走向的整组毛发复测[81 个常规姿态](source/lace32/distance32.json)和[六个特写姿态](source/lace32/angles.json)，每根取四个自由控制点和三个连线中点。采样点未见穿入皮肤，局部间距仍极小。毛根第一段、曲线全长、毛发之间和连续运动仍需检查。骨架只用于试摆，正式动作和完整闭眼尚未制作。

[网页模型](https://yty25.github.io/cat-companion/models/companion-lace32.glb)使用 36,600 束轻量毛片。浏览器近看毛尖和角膜反光与 Blender 的表现有差异。保留第 30 版的取样编号，便于[核对相同位置的毛发](source/lace32/web32/README.md)。

### 复现第 32 版

把第 31 版站姿母版放在仓库根目录，在干净副本中用 Blender 4.5.17 LTS 运行。输出写入 `source/lace32/`。第二行生成临时试摆场景，第三行复查六个特写姿态。

```sh
blender -b --factory-startup --disable-autoexec companion-iris31.blend --python-exit-code 1 -P source/lace32/build.py
SAVE=1 blender -b --factory-startup --disable-autoexec source/lace32/companion-lace32.blend --python-exit-code 1 -P source/lace32/room.py
blender -b --factory-startup --disable-autoexec source/lace32/companion-lace32.blend --python-exit-code 1 -P source/lace32/verify_angles.py
```

## 第三十一版 · 虹膜与鬓毛

[八组同机位对照](https://yty25.github.io/cat-companion/studies/iris31/) · [看正脸瞳距尺](https://yty25.github.io/cat-companion/studies/iris31/?angle=front&version=split&ruler=1#compare) · [Blender 站姿母版](https://github.com/yty25/cat-companion/releases/download/iris31/companion-iris31.blend) · [校验文件](https://github.com/yty25/cat-companion/releases/download/iris31/SHA256SUMS)

第 31 版保留了第 30 版的头骨、眼距、形态键和权重。12,962 根鬓毛顺着颧骨向后梳，眼睛高度的两侧外缘各收回约 6 毫米。这个数值取自正面投影中毛发坐标的 0.1% 和 99.9% 分位。虹膜上半圈增加了蓝灰色反光，保留瞳孔中心和角膜材质。第 31 版的实时入口沿用第 30 版。

[常规动作采样](source/iris31/distance31.json)与[另外六个姿态](source/iris31/angles.json)各检查口鼻、颊侧和颈部的 139,821 根毛发。每根取四个自由控制点和三段连线中点，采样处未发现穿入皮肤。根部第一段、连续曲线和动作间的过渡仍需单独检查。

### 复现第 31 版

使用 Blender 4.5.17 LTS。把第 30 版站姿母版放在项目根目录，从该目录执行下列命令。建议在干净副本中运行，输出会写到 `source/iris31/`。第二行用临时骨架生成仰头看灯的场景。制作动作请保留第一行生成的中立母版。

```sh
blender -b --factory-startup --disable-autoexec companion-chin30.blend --python-exit-code 1 -P source/iris31/build.py
SAVE=1 blender -b --factory-startup --disable-autoexec source/iris31/companion-iris31.blend --python-exit-code 1 -P source/iris31/room.py
```

## 第三十版 · 下巴、瞳孔和颈毛

[转动实时模型](https://yty25.github.io/cat-companion/?view=face&v=30) · [拖动白线比较口鼻](https://yty25.github.io/cat-companion/studies/chin30/?angle=jaw&version=split&detail=chin#compare) · [比较暖光下的眼睛](https://yty25.github.io/cat-companion/studies/chin30/?angle=lamp&version=split#compare) · [从 23 个机位看脸](https://yty25.github.io/cat-companion/studies/chin30/orbit/)

### 选择工程

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend)用于继续建模。选中 `Feline skin`，可调整左右眼睑 `Relax.L` 和 `Relax.R`，以及自定义属性里的视线、聚焦与光照。母版保留细分前的网格、蒙皮权重和可单独梳理的毛发。
- [仰头看灯](https://github.com/yty25/cat-companion/releases/download/chin30/companion-ceiling30.blend)用 30 根试摆骨骼检查下巴、颈肩和仰视时的眼神。两份工程均用 Blender 4.5.17 LTS 复核，可按 F12 渲染。[校验文件](https://github.com/yty25/cat-companion/releases/download/chin30/SHA256SUMS)
- [轻量模型](https://yty25.github.io/cat-companion/models/companion-chin30.glb)保留了脸型和眼睑形变。浏览器用 36,600 张带透明纹理的毛片近似表现毛发，视线和反光由网站控制。独立打开 GLB 时，眼睛和毛发会与 Blender 渲染有所不同。

### 改了哪些地方

正面看，胡须垫保留了两侧厚度。侧面看，下唇和下巴之间的转折更清楚。调整了 116 个口鼻及下颌控制点，毛根、鼻翼、长须和唇线跟随细分后的脸部移动。重梳 2,579 根唇缘短毛，让细毛略微盖住嘴角。瞳孔中心减少散射，保留窗光和眼睑投下的阴影。

围脖下缘的 23,797 根长毛按不同长度和方向分缕。额外检查歪头、仰头和追视姿势后，又修正了 2,384 根颈肩毛。在 81 个动作采样姿势和 6 个拍摄姿势下，每次检查 87,035 根颈肩毛和 44,096 根口鼻毛。所查点位未发现进入皮肤的自由控制点或相邻自由控制点连线的中点。

这项测试不覆盖埋入皮肤的毛根和第一段、曲线的所有位置、毛发之间的碰撞或姿势之间的连续运动。极端仰视时有毛发几乎贴着皮肤。体型和侧脸深度仍是照片估算。完整闭眼、正式动作骨架和步态尚未制作。

### 在 Blender 中复建第 30 版

从 [第 29 版中性母版](https://github.com/yty25/cat-companion/releases/download/dew29/companion-dew29.blend)开始，在可写的工作副本里运行。构建会核对输入文件的 SHA-256，读取 `source/chin30/excursions.npz` 里的毛发坐标，并将工程和验证用索引保存到脚本旁边。同名输出会被替换。下列命令在仓库根目录执行。

```sh
blender -b --factory-startup --disable-autoexec companion-dew29.blend --python-exit-code 1 -P source/chin30/build.py
cd source/chin30
blender -b --factory-startup --disable-autoexec companion-chin30.blend --python-exit-code 1 -P verify_angles.py
SAVE=1 blender -b --factory-startup --disable-autoexec companion-chin30.blend --python-exit-code 1 -P room.py
```

`distance30.json` 记录八条转头路线的抽样结果，`angles.json` 记录六个拍摄姿势。`compare.json` 记录同一批 38,062 根口鼻毛在修改前后的附着情况。可用 `fingerprints.py` 分别生成原工程和复建工程的结构摘要，运行前将环境变量 `REPORT` 设为不同的输出文件名。

## 第二十九版 · 眼里的光与颊边短毛

[滑动对比正脸](https://yty25.github.io/cat-companion/studies/dew29/?angle=front&version=split#compare) · [暖灯下的双眼](https://yty25.github.io/cat-companion/studies/dew29/?angle=lamp&version=split#compare) · [斜侧脸](https://yty25.github.io/cat-companion/studies/dew29/?angle=cheek&version=split#compare)

用 Blender 4.5.17 LTS 打开，按 F12 可渲染。只想继续编辑猫咪时，下载站姿母版即可。

- [第 29 版站姿母版](https://github.com/yty25/cat-companion/releases/download/dew29/companion-dew29.blend)保存了眼睛材质、可梳理的毛发、脸部形态键和蒙皮权重。选中 `Feline skin`，在自定义属性里调节 `GazeX`、`GazeZ`、`Convergence`、`Daylight` 和 `Dusk`。两侧眼睑可分别调节 `Relax.L` 和 `Relax.R`。
- [第 29 版仰头场景](https://github.com/yty25/cat-companion/releases/download/dew29/companion-ceiling29.blend)包含 30 根试摆骨骼和室内反光灯板。正式动作骨架、完整闭眼和步态仍待制作。
- [第 28 版修正版](https://github.com/yty25/cat-companion/releases/download/dew29/companion-drift28b.blend)保留重梳颈肩毛后的状态，便于比较和复建。[下载校验文件](https://github.com/yty25/cat-companion/releases/download/dew29/SHA256SUMS)

瞳孔中央和边缘对环境光的响应分开处理，两只眼睛的虹膜纹理深浅各有变化。重梳两侧鬓毛 11,836 根、胡须垫周围短毛 6,955 根，保留原来的毛根和颈肩毛。第 28 版已调整 6,272 根颈肩毛，并对 13 个附着点做了微调。

八条头颈运动路径合计取 81 个不同姿势。每个姿势检查 87,035 根颈肩毛和上述 18,791 根脸部短毛，每根取 4 个自由控制点及它们之间的 3 个直线中点。所查位置均未进入皮肤。检查没有覆盖有意埋入皮肤的毛根、曲线上其他位置、采样姿势之间的动作或毛发互相碰撞。

[建模过程与检查记录](https://github.com/yty25/cat-companion/tree/main/source/dew29)中，先用第 28 版修正版运行 `build.py` 可复建站姿。打开复建的站姿母版，设置环境变量 `SAVE=1` 后运行 `room.py` 即可创建仰头场景。网页提供两版 Blender 实际渲染的滑动对比，[可旋转的实时模型](https://yty25.github.io/cat-companion/?view=face&v=27)仍为第 27 版。

## 第二十七版 · 眼神与眉间白纹

[旋转模型](https://yty25.github.io/cat-companion/?view=face&v=27) · [放大比较两版的眼睛](https://yty25.github.io/cat-companion/studies/silk27/?angle=front&version=split&detail=eyes#compare) · [仰头时的反光](https://yty25.github.io/cat-companion/studies/silk27/?angle=ceiling&version=split&detail=eyes#compare)

这一轮把瞳孔受环境光的影响和瞳孔收缩分开调整，减轻眉下的暗影，让虹膜的下缘更柔和。仰头时两只眼睛看得更近，窗光随灯位变化。额间白纹朝右偏一点，眼角附近收窄。9,480 根短毛调整了走向，身体与脸部 509,091 根毛发的根部位置保持不变。

### 打开工程

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/silk27/companion-silk27.blend)保留可编辑的皮肤、毛发和蒙皮权重。
- [门后探头](https://github.com/yty25/cat-companion/releases/download/silk27/companion-maple27.blend)和[柜边暖光](https://github.com/yty25/cat-companion/releases/download/silk27/companion-linen27.blend)包含试摆骨架和两个室内场景。[校验文件](https://github.com/yty25/cat-companion/releases/download/silk27/SHA256SUMS)可核对下载结果。

使用 Blender 4.5.17 打开工程，按 F12 渲染。选中 `Feline skin`，调节 `Daylight` 改变瞳孔大小，调节 `Dusk` 观察暗部回光。`GazeX`、`GazeZ` 控制视线，`Convergence` 控制近距离对焦，`Relax.L`、`Relax.R` 分别调节两侧眼睑。

### 转头检查与限制

630 个顶点的权重经过调整。28 个大角度姿势中，局部最大边长比从 1.692 降至 1.470，最小边长比从 0.456 上升到 0.565。第 99 百分位的最差值略有上升，从 1.345 到 1.349。另测了八条头颈路径的 81 个不同采样姿势，颈侧最大边长比约 1.504。两组中都未检出控制网格或细分皮肤自交。这些检查未覆盖采样间动作和全部毛发碰撞。母版尚未配备正式动作骨架，完整眨眼和步态仍待制作。

[网页模型](https://yty25.github.io/cat-companion/models/companion-silk27.glb)约 25 MB，用 36,600 组透明毛片近似毛发。眼部反光与视线效果在网站里实现，单独打开 GLB 时会有差异。近看眉毛和下眼睑仍以 Blender 渲染为准。[第 26 版互动模型](https://yty25.github.io/cat-companion/?view=face&v=26)继续保留。

[本版源文件与复测记录](https://github.com/yty25/cat-companion/tree/main/source/silk27)包含建模和复测脚本。重建时将脚本放在单独目录，用 Blender 4.5.17 后台打开第 26 版站姿母版并执行 `assemble.py`。重新打开生成的母版，可用 `facehd.py` 渲染正面与斜侧面，用 `web_coat.py` 导出网页模型。

## 第二十六版 · 从鼻尖到下巴

[旋转查看第 26 版](https://yty25.github.io/cat-companion/?view=face&v=26) · [比较 7 组同机位渲染](https://yty25.github.io/cat-companion/studies/cedar26/) · [放大正面鼻口](https://yty25.github.io/cat-companion/studies/cedar26/?angle=front&version=split&detail=muzzle#compare) · [对照侧脸](https://yty25.github.io/cat-companion/studies/cedar26/?angle=side&version=split&detail=muzzle#compare)

先看鼻尖到嘴角的曲线，再看两侧脸毛怎样接进白围脖。用滑杆对比第 25 和 26 版，或按住切换按钮查看上一版。对照页使用 Blender 渲染图。

[网页模型](https://yty25.github.io/cat-companion/models/companion-cedar26.glb)约 25 MB，用 36,600 组透明毛片近似毛发。视线与瞳孔效果由网页着色器实现，单独打开 GLB 时会与网站不同。旧版可以通过[第 23 版链接](https://yty25.github.io/cat-companion/?view=face&v=23)打开。

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/cedar26/companion-cedar26.blend)保留可编辑的皮肤网格、毛发和蒙皮权重，适合继续建模和绑定。
- [门后探头](https://github.com/yty25/cat-companion/releases/download/cedar26/companion-maple26.blend)在木地板、门板和圆凳之间观察歪头时的眼神。
- [柜边暖光](https://github.com/yty25/cat-companion/releases/download/cedar26/companion-linen26.blend)可查看帘边暖光下的瞳孔、眉毛和胸前长毛。
- [SHA256SUMS](https://github.com/yty25/cat-companion/releases/download/cedar26/SHA256SUMS) 可核对三份工程。

在 Blender 4.5 中打开工程，按 F12 渲染。选中 `Feline skin`，自定义属性 `Dusk` 从 0 到 1 逐渐降低虹膜对比并偏向暖灰。`Daylight` 单独控制瞳孔收放和虹膜亮度。`GazeX`、`GazeZ` 控制视线，`Convergence` 调整近处对焦。形态键 `Relax.L`、`Relax.R` 可单独调节左右眼睑。主灯移动或变色，角膜上的窗光会跟着变。

这次移动了 219 个基础网格顶点，连同鼻翼、唇线、胡须和对应的毛根一起调整。口鼻与两侧面颊的自由毛发控制点重新梳理，眼下棕白分界左右略有不同。虹膜增加了一层有明暗变化的纤维，角膜上的窗格随灯位改变。正脸瞳孔还是偏暗，侧脸下颌的过渡也有待细修。

站姿母版保留原布线、蒙皮权重和毛发附着坐标。八条头颈路径上共 81 个不同采样姿势，另有 28 个大角度姿势，均未检出皮肤控制网格和细分表面自交。颈侧局部仍有拉伸，测试没有覆盖每一帧和所有毛发碰撞。两个室内工程使用试摆骨架，完整闭眼与步态尚未完成。

[本版源文件与复测记录](https://github.com/yty25/cat-companion/tree/main/source/cedar26)中包含重建脚本。用 Blender 4.5.17 在后台打开第 25 版站姿母版，载入同目录的 `assemble.py` 即可另存第 26 版。建议在空目录中重建，避免覆盖自己的修改。运行同目录的 `web_coat.py` 可从第 26 版站姿母版导出网页模型。

## 第二十五版 · 门后的一眼

[看六组新旧渲染，局部放大眼神、额纹和围脖](https://yty25.github.io/cat-companion/studies/opal25/) · [旋转查看第二十三版轻量模型](https://yty25.github.io/cat-companion/?view=face&v=23)

门边和柜边的两张探头照都用 Blender 搭了室内场景。打开工程可以移动相机、挪动光源，或调整头部和耳朵的角度。页面只展示模型渲染。

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/opal25/companion-opal25.blend)保留可编辑的皮肤网格、毛发和蒙皮权重，适合继续建模和绑定。
- [门后探头](https://github.com/yty25/cat-companion/releases/download/opal25/companion-maple25.blend)在木地板、门板和圆凳之间观察歪头时的眼神。
- [柜边暖光](https://github.com/yty25/cat-companion/releases/download/opal25/companion-linen25.blend)可查看帘边暖光下的瞳孔、眉毛和胸前长毛。
- [SHA256SUMS](https://github.com/yty25/cat-companion/releases/download/opal25/SHA256SUMS) 可核对三份工程。

在 Blender 4.5 中打开工程，按 F12 渲染。选中 `Feline skin`，自定义属性 `Dusk` 从 0 到 1 逐渐降低虹膜对比并偏向暖灰。`Daylight` 单独控制瞳孔收放和虹膜亮度。`GazeX`、`GazeZ` 控制视线，`Convergence` 调整近处对焦。形态键 `Relax.L`、`Relax.R` 可单独调节左右眼睑。主灯移动或变色，角膜上的窗光会跟着变。

额头白纹的尖端收窄，眉毛和脸颊的颜色过渡更柔和。调整了 8,283 根脸部毛发和 49,488 根胸前长毛的走向。身体的 509,091 个毛根和原有表面坐标保持不变。八条头颈运动路径的 81 个采样姿势和另外 28 个大角度试姿均未检出基础皮肤及细分表面自交。颈侧局部拉伸仍明显。测试未覆盖连续动作和所有毛发碰撞。两个室内场景使用试摆骨架，完整闭眼和行走动作还未完成。

## 第二十四版 · 柜边探头

[看柜边暖光与多角度对照](https://yty25.github.io/cat-companion/studies/willow24/) · [打开第二十三版互动模型](https://yty25.github.io/cat-companion/?view=face&v=23)

这是可编辑的 Blender 预览。新做的柜边场景里，猫歪着头从柜板后探出脸。窗帘、柜板和光源都在场景里，可以移动相机检查遮挡和眼里的反光。预览页只展示模型渲染。站点里的实时互动模型仍为第二十三版。

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/willow24/companion-willow24.blend)保留全身毛发、眼睑和视线控制。用它继续建模和绑定。
- [柜边探头](https://github.com/yty25/cat-companion/releases/download/willow24/companion-linen24.blend)包含暖光、布帘、柜板与歪头姿势。
- [仰头看灯](https://github.com/yty25/cat-companion/releases/download/willow24/companion-ceiling24.blend)单独转动了左耳，适合比较耳尖轮廓。
- [低头窗光](https://github.com/yty25/cat-companion/releases/download/willow24/companion-seat24.blend)可近看鼻梁短毛、眉须和角膜反射。

在 Blender 4.5 中打开工程后按 F12 可重渲。站姿下猫的左耳尖降低约 2.7 毫米，右耳尖降低约 1.7 毫米。37,200 根耳毛沿原有附着位置跟随耳廓。调整了 52 根胡须和眉须的弯曲与粗细，长度和根部位置保持不变。鼻梁处缩短了 2,410 根毛，鼻头上沿透出少量粉色。

肩部 237 个顶点重新分配了颈部和胸部的权重。8 条头颈路径的 81 个抽样姿态中，皮肤网格最大边长比由 1.775 降至 1.646，仍有局部拉伸。这些姿态和另外 28 个大角度姿态均未检出皮肤基础网格或细分表面自交。检查未覆盖所有连续帧、眼球及毛发碰撞。测试骨架供姿势检查使用，完整闭眼和行走尚未完成。

[四份工程的校验文件](https://github.com/yty25/cat-companion/releases/download/willow24/SHA256SUMS)

## 第二十三版 · 眼里的窗光与嘴角

[看正脸](https://yty25.github.io/cat-companion/?view=face&v=23) · [低头换光](https://yty25.github.io/cat-companion/studies/veil23/?angle=nook&version=after&light=seat) · [两版嘴角](https://yty25.github.io/cat-companion/studies/veil23/?angle=muzzle&version=split) · [侧身与尾尖](https://yty25.github.io/cat-companion/studies/veil23/?angle=flank&version=split)

低头近照可以在标准灯和窗光之间切换。两张图用了同一姿势和机位，可以看眼睛里的反射怎样随光源移动。选「拖动对比」可在标准灯下对照第二十二版和第二十三版。再放大嘴角，沿着鼻尖往下看唇沟、须垫和下巴短毛。

这次调整了蓝灰色虹膜和角膜的反射，收圆鼻尖，改变了嘴角弧线。胸腹、脸部和尾部等区域合计有 69,125 根毛的形状发生变化。尾巴下端的长毛顺着尾芯分束垂下。身体和耳朵合计保留 546,291 根毛发曲线，毛根位置保持不变。

两侧上眼睑各重新分配了 32 个控制点的位移。分别把左右 Relax 调到 1，皮肤网格边长相对静置状态的最大倍数从 1.95 和 2.11 降到 1.45 和 1.45。低头近照中，两眼可见角膜的投影面积变化均小于 0.1%。测量按 900 × 1200 像素计算，未计毛发和景深。

### 用 Blender 4.5 打开工程

- [站姿母版](https://github.com/yty25/cat-companion/releases/download/veil23/companion-veil23.blend)可在 Feline skin 的形态键里单独调节 Relax.L 和 Relax.R。
- [低头标准灯](https://github.com/yty25/cat-companion/releases/download/veil23/companion-nook23.blend)和[低头窗光](https://github.com/yty25/cat-companion/releases/download/veil23/companion-seat23.blend)保留近摄镜头、姿势和景深。按 F12 可重渲。
- [窗光正脸](https://github.com/yty25/cat-companion/releases/download/veil23/companion-window23.blend)可查看鼻翼两侧的阴影和眼中反光。
- [室内仰头](https://github.com/yty25/cat-companion/releases/download/veil23/companion-ceiling23.blend)包含检查头颈形变的测试骨架。

[下载校验文件](https://github.com/yty25/cat-companion/releases/download/veil23/SHA256SUMS) · [查看动作抽检记录](https://github.com/yty25/cat-companion/blob/veil23/source/veil23/motion-final.json)

8 条头颈运动路径共抽检 81 个姿态，皮肤基础网格和细分表面均未检出自交，复位误差为零。抽检没有覆盖帧间、毛发和眼球碰撞。斜向抬头时前腿上方仍有局部拉伸，完整闭眼和行走尚未完成。侧脸深度与体型比例按照片估算。互动模型简化了毛发，细节以 Blender 渲染为准。

## 第二十二版 · 低头时的眼睑与额间白毛

[看正脸](https://yty25.github.io/cat-companion/?view=face&v=22) · [低头近照](https://yty25.github.io/cat-companion/studies/plume22/?angle=nook&version=split) · [放大额间白斑](https://yty25.github.io/cat-companion/studies/plume22/?angle=front&version=split) · [颈胸长毛](https://yty25.github.io/cat-companion/studies/plume22/?angle=ruff&version=split)

对照页左侧为第二十一版，右侧为第二十二版。两版低头近照使用相同的机位、姿势和灯光。把分隔线拖过画面右侧的眼睛，可以看到上眼睑盖住更多虹膜，近侧眼睛仍然露出一圈蓝灰色。切到正脸，选「额间白斑」放大白毛顶端。胸前的长毛分成了长短交错的几层。

- [站姿工程](https://github.com/yty25/cat-companion/releases/download/plume22/companion-plume22.blend)保留 546,291 根毛发曲线。选中 Feline skin，用形态键 Relax.L 和 Relax.R 分别调节上眼睑。自定义属性 GazeX、GazeZ、Convergence 和 Daylight 可调视线、近距会聚和瞳孔大小。
- [低头工程](https://github.com/yty25/cat-companion/releases/download/plume22/companion-nook22.blend)保留了低头近照的头颈姿势、透视机位和景深。
- [窗光工程](https://github.com/yty25/cat-companion/releases/download/plume22/companion-window22.blend)以稍低的机位检查白色须垫、鼻翼与眼睛反光。
- [仰头工程](https://github.com/yty25/cat-companion/releases/download/plume22/companion-ceiling22.blend)保存了测试骨架和室内灯光。用 Blender 4.5 打开后按 F12 可重渲。

两版低头近照以 900 × 1200 像素测量。计算皮肤遮挡后，远侧可见角膜的投影从 3,787 缩至 2,875 像素，近侧从 8,483 缩至 7,827 像素。测量只计算模型表面，未计毛发与景深。

保留了 35 个网格的基础形状和拓扑。共调整 65,466 根毛发的曲线以及 754 个颈肩顶点的蒙皮权重。毛根附着点不变。[下载页](https://github.com/yty25/cat-companion/releases/tag/plume22)附有四个工程的 SHA-256 校验文件。

侧脸深度和身体比例依照片估算。颈部大角度转动仍有拉伸，测试骨架只用于检查姿势。尚未完成闭眼、目标追踪和步行动画。网页使用简化毛发，近看细节以 Blender 渲染为准。

## 第二十一版 · 上眼睑与低头眼神

[看正脸](https://yty25.github.io/cat-companion/?view=face&v=21) · [低头近照对照](https://yty25.github.io/cat-companion/studies/focus21/?angle=nook&version=split) · [单眼近景](https://yty25.github.io/cat-companion/studies/focus21/?angle=macro&version=split) · [全身侧面](https://yty25.github.io/cat-companion/studies/focus21/?angle=flank&version=split)

对照页左侧为第二十版，右侧为第二十一版。拖动低头近照上的分隔线，可以看到上眼睑盖住了更多虹膜，蓝灰色集中在下缘。鼻尖下缘更圆，两侧唇线微微上提，长须向外舒展。两版使用相同的低头角度、镜头和灯光。

- [站姿工程](https://github.com/yty25/cat-companion/releases/download/focus21/companion-focus21.blend)保留 546,291 根毛发曲线。选中 Feline skin，用形态键 Relax.L 和 Relax.R 分别调节上眼睑。自定义属性 GazeX、GazeZ、Convergence 和 Daylight 可调视线、近距会聚和瞳孔大小。
- [低头工程](https://github.com/yty25/cat-companion/releases/download/focus21/companion-nook21.blend)保留了低头近照的头颈姿势、透视机位和景深。
- [窗光工程](https://github.com/yty25/cat-companion/releases/download/focus21/companion-window21.blend)以稍低的机位检查白色须垫、鼻翼与眼睛反光。
- [仰头工程](https://github.com/yty25/cat-companion/releases/download/focus21/companion-ceiling21.blend)保存了测试骨架和室内灯光。用 Blender 4.5 打开后按 F12 可重渲。

本轮调整了 79,797 根面部毛发的走向。与第二十版比较，35 个网格的拓扑和蒙皮权重保持一致。原始毛根附着点不变，其中 18,498 根在上眼睑及眉弓一带随新曲面移动。[下载页](https://github.com/yty25/cat-companion/releases/tag/focus21)附有四个工程的 SHA-256 校验文件。

侧脸深度与身体比例仍按照片估算。互动网页使用简化毛发，视线通过虹膜与瞳孔位移模拟。大幅转头仍会挤压颈侧网格，尚未完成闭眼、目标追踪或步行动画。

## 第二十版 · 鼻口、耳绒与长毛

[鼻口近景](https://yty25.github.io/cat-companion/studies/velvet20/?angle=muzzle&version=split) · [正脸对照](https://yty25.github.io/cat-companion/studies/velvet20/) · [全身侧面](https://yty25.github.io/cat-companion/studies/velvet20/?angle=flank&version=split) · [互动看脸](https://yty25.github.io/cat-companion/?view=face&v=20)

在同一机位下拖动分隔线，左侧是第十九版，右侧是第二十版。鼻翼略微抬高，鼻尖向唇沟收窄，须垫上的白毛顺着嘴角向外散开。耳窝的细绒更柔和，耳缘保留了深色的短毛。全身侧面可以放大看背部到后腿的毛束。

- [站姿工程](https://github.com/yty25/cat-companion/releases/download/velvet20/companion-velvet20.blend)保留 546,291 根毛发曲线。选中 Feline skin，使用 GazeX 和 GazeZ 调整视线，Convergence 控制远近，Daylight 改变瞳孔大小。形态键 Relax.L 和 Relax.R 分别调整两侧的上眼睑。
- [窗光正脸](https://github.com/yty25/cat-companion/releases/download/velvet20/companion-window20.blend)使用略低的机位和较柔和的光线，适合观察鼻头轮廓、眼睑和短毛。
- [仰头工程](https://github.com/yty25/cat-companion/releases/download/velvet20/companion-ceiling20.blend)保存了仰头时的测试姿势与室内灯光。用 Blender 4.5 打开后按 F12 可重渲。

本版修改了鼻头、两侧鼻孔和唇沟的曲面，调整了 117,097 根主体毛发、7,743 根耳部绒毛的走向。与第十九版逐项比对，35 个网格的拓扑、蒙皮权重及全部毛根位置保持一致。[发布页](https://github.com/yty25/cat-companion/releases/tag/velvet20)附有三个工程的 SHA-256 校验文件。

体型和侧脸由照片估算。互动网页用简化毛发，视线通过虹膜与瞳孔位移模拟。仰头工程中的骨架用于检查变形，目前没有完整闭眼、目标追踪或行走动画。

## 第十九版 · 鼻梁白毛与蓝灰色虹膜

[正脸对照](https://yty25.github.io/cat-companion/studies/bridge19/) · [窗边光线](https://yty25.github.io/cat-companion/studies/bridge19/#window) · [单眼特写](https://yty25.github.io/cat-companion/studies/bridge19/?angle=macro&version=split) · [互动看脸](https://yty25.github.io/cat-companion/?view=face&v=19)

拖动分隔线，看两眼之间的白毛如何沿着眼角收边。眉上较长的浅毛向后梳，鬓角和白色围脖交界处的毛束交错垂落。蓝灰色虹膜增加了不规则的纤维和小凹纹，瞳孔里的主反光随灯位移动。对照页左、右两图分别取自第十八版和第十九版的 Blender 渲染。

- [站姿工程](https://github.com/yty25/cat-companion/releases/download/bridge19/companion-bridge19.blend)保留 546,291 根毛发曲线。选中 Feline skin，在自定义属性中用 GazeX、GazeZ 调整视线，用 Convergence 调整远近，用 Daylight 调整瞳孔。形态键 Relax.L 和 Relax.R 分别控制左右上眼睑。
- [窗光工程](https://github.com/yty25/cat-companion/releases/download/bridge19/companion-window19.blend)使用稍低的机位，眼睑微微抬起。四块反射板只在光泽反射中可见。
- [仰头工程](https://github.com/yty25/cat-companion/releases/download/bridge19/companion-ceiling19.blend)保存了室内灯带和仰头测试姿势。打开后按 F12 可重渲对应视角。

本版调整了 99,632 根主体毛发曲线。与第十八版逐项比较，35 个网格的顶点、拓扑和蒙皮权重均未改变，509,091 根主体毛发的根部位置一致。可在 [发布页](https://github.com/yty25/cat-companion/releases/tag/bridge19)下载校验文件。

体型与侧脸按照片估算。网页使用简化毛发，视线由虹膜和瞳孔位移模拟。当前只有变形测试用骨架，尚无完整闭眼、目标追踪或行走动画。

## 第十八版 · 额头白斑与鼻口

[互动看脸](https://yty25.github.io/cat-companion/?view=face&v=18) · [正脸对照](https://yty25.github.io/cat-companion/studies/blaze18/) · [仰头近看](https://yty25.github.io/cat-companion/studies/blaze18/?angle=ceiling&version=split) · [鼻口特写](https://yty25.github.io/cat-companion/studies/blaze18/?angle=muzzle&version=split)

拖动正脸对照图的分隔线，可以看到额头白毛在眉心展开、往上收短，顶端有一小束偏向画面右侧。鼻翼下缘稍低，唇线在两侧以不同弧度收进颊毛。室内仰头场景调整了左右耳朵、灯带、色温和机位。正脸与鼻口两组沿用上一版的相机和灯光，便于单独判断形状变化。

- [站姿工程](https://github.com/yty25/cat-companion/releases/download/blaze18/companion-blaze18.blend)保留 546,291 根毛发曲线和蒙皮权重。选中 Feline skin，在自定义属性中用 GazeX、GazeZ 调整视线，用 Convergence 调整远近，用 Daylight 调整瞳孔。形态键 Relax.L 和 Relax.R 分别控制左右上眼睑。
- [仰头工程](https://github.com/yty25/cat-companion/releases/download/blaze18/companion-ceiling18.blend)保留室内灯光、相机和 30 根测试骨骼。两个工程都可在 Blender 4.5 LTS 中独立打开，按 F12 渲染。

本版调整了 6,994 根主毛发曲线。与第十七版逐项核对后，35 个网格的拓扑和蒙皮权重、509,091 根主毛发的原始根部位置均保持不变。

体型和侧脸按照片估算。网页版简化了毛发，近距视线由虹膜和瞳孔位移模拟。完整闭眼、目标追踪和行走动画尚未制作。

## 第十七版 · 眼睑、视线与领毛

[互动看脸](https://yty25.github.io/cat-companion/?view=face&v=17) · [双眼对比](https://yty25.github.io/cat-companion/studies/iris17/) · [切换远近](https://yty25.github.io/cat-companion/studies/iris17/#focus-distance) · [室内仰头](https://yty25.github.io/cat-companion/studies/iris17/?angle=ceiling&version=split)

从眼角看起。外眼角收圆，下眼睑沿着新的弧度留了一条薄薄的泪线。虹膜上缘压暗，下缘保留蓝灰色。勾选“看近处”时，两侧虹膜略微向内靠，灯光的倒影留在角膜上。切换到斜侧面，可以看到眉上的浅色长毛和分束下垂的白领毛。

两个工程都可以在 Blender 4.5 LTS 中独立打开，按 F12 渲染。

- [站姿模型](https://github.com/yty25/cat-companion/releases/download/iris17/companion-iris17.blend)保留蒙皮权重和 546,291 根毛发曲线。选中 Feline skin，在自定义属性中把 Convergence 从 0 调到 1，左右虹膜各向内移动约 0.75 毫米。GazeX 和 GazeZ 调节水平和垂直视线，Daylight 调节瞳孔大小。形态键 Relax.L 和 Relax.R 可以分别调整两侧眼睑。
- [室内仰头场景](https://github.com/yty25/cat-companion/releases/download/iris17/companion-ceiling17.blend)保留 30 根测试骨骼、约 62° 俯拍机位和室内灯带。近距注视设为 0.64，可与[另一机位的仰头渲染](https://yty25.github.io/cat-companion/studies/iris17/?angle=upward&version=split)比较。

当前通过移动虹膜和瞳孔模拟注视，还不能自动追踪物体、完全闭眼或行走。体型依据照片估算，网页版为便于旋转使用简化的毛发面片。

## 第十六版 · 鼻尖、须垫与视线

[互动模型](https://yty25.github.io/cat-companion/?view=face&v=16) · [鼻口对比](https://yty25.github.io/cat-companion/studies/profile16/) · [仰头对比](https://yty25.github.io/cat-companion/studies/profile16/?angle=upward&version=split) · [室内灯光](https://yty25.github.io/cat-companion/studies/profile16/#ceiling)

鼻翼略宽，鼻尖下缘更圆。两侧须垫沿脸颊展开，短毛绕着胡须根部分开。下巴的短绒向后收进胸毛。切换网页上的视线方向时，可以保留当前眼睑开度和瞳孔大小。

**两个 Blender 4.5 LTS 工程都能独立打开**，按 F12 查看渲染。

- [站姿模型](https://github.com/yty25/cat-companion/releases/download/profile16/companion-profile16.blend)保留 546,291 根毛发曲线和蒙皮权重，适合继续改形。选中 Feline skin，在自定义属性中调节 GazeX 和 GazeZ，范围为 −1 到 1。正面观察时，正值分别向画面右侧和上方看。Daylight 控制瞳孔大小，形态键 Relax.L 与 Relax.R 控制两侧眼睑。
- [仰头场景](https://github.com/yty25/cat-companion/releases/download/profile16/companion-ceiling16.blend)另存了 30 根骨骼的测试姿势、室内灯带和约 62° 的俯拍机位。与对比页中 47° 的固定机位分开，方便核对眼神与颏下毛流。

视线通过小幅移动虹膜和瞳孔实现，完整眼球旋转、近物会聚、完全闭眼和行走动画留待后续。身材按照片估算。网页为方便旋转，采用简化的毛发面片。

[视线测试](source/profile16/verify_focus.py) · [仰头测试](source/profile16/raised-check.json) · [鼻口与胡须](source/profile16/facial-distances.json) · [四肢与毛根](source/profile16/deformation-check.json) · [校验值](source/profile16/SHA256SUMS)

## 第十五版 · 角膜、鼻口与耳廓

[转动模型](https://yty25.github.io/cat-companion/?view=face&v=15) · [双眼对比](https://yty25.github.io/cat-companion/studies/detail15/?angle=eyes&version=split) · [耳廓对比](https://yty25.github.io/cat-companion/studies/detail15/?angle=ear&version=split) · [抬头和歪头](https://yty25.github.io/cat-companion/studies/detail15/#lift) · [下载 Blender 工程](https://github.com/yty25/cat-companion/releases/download/detail15/companion-detail15.blend)

把第十四、十五版放在同一机位下对照。眼睛近照里能看到，摄影棚地面在瞳孔上留下的横线消失了，窗光仍然跟随灯位。下巴后面的短绒接到胸前领毛，鼻翼略收，鼻梁到粉色鼻头的交界多了一层短绒。耳窝更暗，耳底有向外生长的浅色毛束。

在 Blender 4.5 LTS 中打开 companion-detail15.blend，按 F12 查看 Cycles 渲染。选中 Feline skin，用 Relax.L、Relax.R 单独调整两侧眼睑。−0.15 适合好奇地抬头，0 为平视，1 为放松，眉须会随之移动。自定义属性 Daylight 从 −1 到 1 调节瞳孔大小。网页上可切换平视、好奇、放松、日光、暗光，眼神预设独立于棚灯。

Blender 工程保留 546,291 根毛发曲线，网页用 36,600 张毛发面片。站姿和侧面尺寸按照片估计，网格保留了骨骼权重。测试过小幅屈伸、转耳和头尾动作，测试骨架没有保存在工程里。完整闭眼、眼球追踪和行走控制尚未制作。

[十组眼睑测试](source/detail15/controls/posing.json) · [皮肤和毛根](source/detail15/deformation-check.json) · [鼻翼、唇线和须根](source/detail15/facial-distances.json) · [三种灯位](source/detail15/glints.json) · [工程校验值](source/detail15/SHA256SUMS)

## 第十四版眼神与毛流

[转动模型](https://yty25.github.io/cat-companion/?view=face&v=14) · [第十三、十四版双眼对照](https://yty25.github.io/cat-companion/studies/gaze14/?angle=eyes&version=split) · [换灯观察](https://yty25.github.io/cat-companion/studies/gaze14/#light) · [歪头和抬头](https://yty25.github.io/cat-companion/studies/gaze14/#lift) · [下载 Blender 工程](https://github.com/yty25/cat-companion/raw/refs/heads/main/source/companion-gaze14.blend)

上眼睑稍微落下，两眼露出的蓝灰色虹膜宽度不同。下巴中央更圆，眉须和胡须弧度各异，耳根、额头白斑和颈毛分成了长短不同的毛束。对照页可切换九个角度和局部。三张换灯特写使用同一机位、曝光、姿态和瞳孔，只移动场景主灯。

用 Blender 4.5 LTS 打开工程，按 F12 查看 Cycles 渲染。选中 Feline skin，分别调整形态键 Relax.L、Relax.R 放松眼睑。同侧的眉须会跟着移动。自定义属性 Daylight 控制瞳孔大小，−1 为暗光，0 为平视，1 为日光。这个属性独立于场景灯。角膜反射由灯光带动的反射面和按视线计算的小光源高光共同形成。

网页端使用 36,600 张毛发面片，并把眼睑与眉须的变化合并为一组。Blender 母版有 546,291 根毛发曲线。站姿和侧面尺寸按照片估计，皮肤保留骨骼权重。已检查小幅屈伸和头部姿态，测试骨架未保存在工程中。尚未完成整套骨架、完整眨眼和动作。

[灯位联动](source/gaze14-reflection.json) · [七组眼睑动作](source/gaze14-lids.json) · [鼻口与须根](source/gaze14-distances.json) · [眼球与角膜](source/gaze14-eyes.json) · [抬头和歪头](source/gaze14-poses.json) · [身体与耳朵](source/gaze14-check.json)

## 第十三版下巴与须垫

[互动近景](https://yty25.github.io/cat-companion/?view=face&v=13) · [抬头对照](https://yty25.github.io/cat-companion/studies/jaw13/?angle=lift&version=split) · [暖光肖像](https://yty25.github.io/cat-companion/studies/jaw13/portrait.webp) · [Blender 工程](source/companion-jaw13.blend)

抬头时，短圆的下巴和蓬松的胸前领毛之间有一道浅阴影。本次把下颌前缘略向前推，收短下巴底部的绒毛。两侧须垫的毛发沿着胡须根部向外分开，胡须有不同的弯曲和下垂幅度。可在八个视角拖动比较两版模型。第四种眼神“暗光”会放大瞳孔。光线模式手动调节眼睛，场景灯光保持不变。

工程包含 546,291 根毛发曲线和 7,722 个皮肤控制点。用 Blender 4.5 LTS 打开并按 F12 查看毛发。在 Feline skin 的形态键中调节 Relax.L 和 Relax.R，在自定义属性中调节 Daylight（−1 到 1）。网页互动预览使用 36,600 张毛发面片。模型保留站立姿态和骨骼权重，测试骨架未存入工程。完整闭眼和动作绑定仍待制作。站姿、侧面尺寸按照片估算。

[姿势](source/jaw13-poses.json) · [眼睑](source/jaw13-lids.json) · [虹膜](source/jaw13-eyes.json) · [须根与鼻口](source/jaw13-distances.json) · [皮肤与权重](source/jaw13-check.json)

## 第十二版鼻口与表情

[第十一、十二版鼻口特写](https://yty25.github.io/cat-companion/studies/muzzle12/?angle=muzzle&version=split) · [四种角度和光线](https://yty25.github.io/cat-companion/studies/muzzle12/#lift) · [Blender 工程](source/companion-muzzle12.blend)

按两眼的间距对齐歪头和抬头的照片后，调低鼻头的粉色区域，重塑鼻翼和鼻孔的内弯，缩短嘴角露出的唇线。须垫上的短毛绕过胡须根部，向两侧散开。额头的白毛分出长短不同的几束。七组对照使用同一机位。另有四幅头部姿态渲染和一幅室内暖光肖像。

工程使用 Blender 4.5 LTS 制作，包含 546,243 根毛发曲线。按 F12 可渲染正面。选中 Feline skin，可在形态键中分别调整 Relax.L 和 Relax.R，在自定义属性中调整 Daylight。设为 −1 时瞳孔放大，0 为平视，1 为日光下收窄。已检查部分闭眼和小幅屈伸，完整骨架、眨眼及步行动作仍待制作。网页端使用简化的毛发和四组预设神态。早期对照页保留各版静帧和独立工程，互动模型始终展示最新版。

[鼻口及胡须距离](source/muzzle12-distances.json) · [眼睑](source/muzzle12-lids.json) · [虹膜](source/muzzle12-eyes.json) · [头部姿态](source/muzzle12-poses.json) · [皮肤与权重](source/muzzle12-check.json)

## 第十一版眼神、胸毛和站姿

[互动模型](https://yty25.github.io/cat-companion/?view=face&v=11) · [眼睛近照](https://yty25.github.io/cat-companion/studies/nuance/?angle=eyes&version=split) · [站姿对照](https://yty25.github.io/cat-companion/studies/nuance/?angle=standing&version=split) · [Blender 工程](source/companion-nuance.blend)

这一版调整了上眼睑下方的阴影和虹膜下缘的明暗，左右眼参考同一扇窗的实际距离计算反光。鼻翼的转折更清楚，唇角略向下。下巴两侧的胸毛向外分开，后背到臀部的过渡放缓。两版对照采用同一机位。站立时的背线仍为估计。

母版使用 546,083 根毛发曲线，保留下文列出的三项神态控制。网页模型通过 36,600 张毛发面片简化显示，支持旋转、缩放和手动切换神态。打开 Blender 工程可分别调整左右眼睑。

[皮肤与权重验证](source/nuance-check.json) · [眼睑测试](source/nuance-lids.json) · [角膜及虹膜检查](source/nuance-eyes.json) · [鼻翼、唇线和胡须根部](source/nuance-distances.json) · [抬头姿态检查](source/nuance-poses.json)

## 第十版脸型与眼神

[与第九版对照](https://yty25.github.io/cat-companion/studies/likeness/?angle=side&version=split) · [歪头和抬头](https://yty25.github.io/cat-companion/studies/likeness/#lift) · [下载 Blender 母版](source/companion-likeness.blend)

新增的抬头照片能看清鼻翼、上唇中沟和下巴。第十版重塑了鼻梁和两侧须垫，收窄额头白斑的上部，调整耳廓、浅色眉毛和后颈白毛的走向。转台短片在同一模型上展示眼睑与瞳孔的变化。原照片及含原照的对照图均留在本机。

在 Blender 4.5 LTS 打开工程，选中 `Feline skin`。在物体数据属性中调整形态键 `Relax.L` 和 `Relax.R`，在物体的自定义属性中调整 `Daylight`。用 Cycles 渲染查看虹膜与高光。

| 神态 | 左上眼睑 | 右上眼睑 | Daylight |
| --- | ---: | ---: | ---: |
| 平视 | 0 | 0 | 0 |
| 放松 | 0.85 | 0.75 | 0.12 |
| 日光 | 0.16 | 0.075 | 1 |

日光预设手动收小瞳孔。母版有 546,125 根毛发曲线，网页用 36,600 张透明毛发面片和一组联动的眼睑形变近似。下载的 GLB 保留放松形态，动态瞳孔及角膜反光由网页着色器实现。

[皮肤和权重检查](source/likeness-check.json)覆盖自然站姿、抬腿、转头、摆尾和转耳。[眼睑测试](source/likeness-lids.json)检查七组开度下的眼部开口和眉毛移动。[抬头测试](source/likeness-poses.json)检查歪头与抬头时的皮肤自交。还可查看[口鼻贴合距离](source/likeness-distances.json)和[双眼可见范围](source/likeness-eyes.json)。模型的身高和侧面深度为照片估算。母版只保留权重和局部神态控制，上眼睑可降到半睁，完整闭眼和正式动作骨架尚未制作。

## 第九版眼神与毛流

[双眼放大对照](https://yty25.github.io/cat-companion/studies/expression/?angle=eyes&version=split) · [胸毛对照与转台视频](https://yty25.github.io/cat-companion/studies/expression/?angle=ruff&version=split) · [Blender 工程](source/companion-expression.blend)

第九版分别调整了两侧眼睑的弧线、内眼角的小块深色毛和虹膜下缘的明暗。眼睛里的窗光会随视角移动。耳根、颊毛与白色胸毛分层梳理，肩颈两侧收窄，胸前中间的毛束长一些。对照页采用相同机位的两版 Blender 渲染，可以拖动分隔线，也可以单独放大一只眼睛。

Blender 母版包含 504,051 根毛发曲线。互动版用 36,600 张带透明纹理的面片近似毛发，并按视角调整绘制顺序。体型和侧脸深度由照片估算。原始照片和含有原照的对比图仅保存在本地。

[眼部检查](source/expression-eyes.json)分别沿 240 个方向检查虹膜和角膜的可见范围。[口鼻贴合记录](source/expression-distances.json)测量鼻翼、唇线和胡须根部与皮肤的距离。[临时骨架测试](source/check_expression.py)检查抬腿、转头、摆尾和耳朵转动时的[形变](source/expression-check.json)。工程保留自然站姿和权重，尚未制作正式动作骨架和眨眼控制。

## 第八版口鼻与颊毛

[口鼻特写对比](https://yty25.github.io/cat-companion/studies/muzzle/?angle=muzzle&version=split) · [正脸、斜侧与视频](https://yty25.github.io/cat-companion/studies/muzzle/) · [下载 Blender 工程](source/companion-muzzle.blend)

本版沿用第七版的眼睛和拍摄机位，重新雕刻了鼻翼、鼻下沟、两侧须垫和下巴。口鼻特写采用相同的镜头和灯光。放大后可切换鼻翼、唇线两个区域。深色面罩下缘按平视照的位置重新梳理，另补了耳根和额头的绒毛。侧脸隐藏了地面远端的边线，保留地面反光。

Blender 文件里有 450,028 根毛发曲线，网页采用 36,600 个毛发面片。原始照片未随站点发布。侧脸深度和体型来自照片估算，模型仍是自然站姿，尚未制作正式动作骨架。

[口鼻贴合检查](source/check_seams.py)记录鼻翼、鼻孔、唇线与胡须根部到相邻表面的[距离](source/facial-distances.json)。这些距离用于检查模型部件的贴合程度。另有[临时骨架检查](source/check_muzzle.py)及[形变记录](source/muzzle-check.json)。

## 第七版眼神与耳廓

[眼部特写对照](https://yty25.github.io/cat-companion/studies/gaze/?angle=eyes&version=split) · [多角度渲染与视频](https://yty25.github.io/cat-companion/studies/gaze/) · [Blender 母版](source/companion-gaze.blend)

第六版和第七版使用相同机位。选择“拖动对比”，用手指、鼠标或方向键移动分隔线。打开“局部放大”后，可在图下切换观察区域。正脸可看眼睑和双耳，眼部特写可分别看左右两侧的虹膜，斜侧和侧脸可检查耳廓边缘和耳根绒毛。

母版将虹膜、角膜和下眼睑的泪液边缘分开建模。耳廓各有 18,600 根独立跟随的绒毛。互动模型用带纹理的面片近似毛发，按视角计算角膜反光。对照图与视频来自 Blender 渲染，细节以母版为准。第七版加了一盏模拟地面反光的柔光灯，便于看清下巴和眼下的轮廓。

[眼睑检查](source/check_eyes.py)从每只眼的正面沿 240 个方向检查虹膜和角膜的露出范围，[结果](source/apertures.json)可用于核对遮挡。[临时骨架测试](source/check_gaze.py)另行检查皮肤和耳毛[变形](source/gaze-check.json)。模型采用自然站姿，尚无正式骨架或表情动画。

## 第六版面部对照

[同机位对照与多角度视频](https://yty25.github.io/cat-companion/studies/portrait/) · [Blender 母版](source/companion-portrait.blend)

对照页默认显示第六版正脸。选择“拖动对比”，左右移动分隔线即可比较同一机位下的第五版和第六版。也可以切换至斜侧或侧脸，观察眼睑、鼻梁、下巴和脸颊毛流。分隔线支持方向键调节。

互动版根据视角计算两眼的窗光反射。[临时骨架检查脚本](source/check_portrait.py)和[检查结果](source/portrait-check.json)记录了模型的变形测试。

## 第五版面部精修

[正脸、斜侧与全身对照](https://yty25.github.io/cat-companion/studies/face/) · [Blender 母版](source/companion-face.blend)

以第 8 张照片的眼距和鼻唇位置为主要参照，重塑了眼睑、须垫和下巴。虹膜以两眼各自的照片采样为基础，补入径向纹理和高光。鼻翼、鼻孔、唇线和胡须是独立的三维网格，随头部移动。尚无表情控制器或正式动作骨架。[临时骨架测试](source/check_face.py)和[结果](source/face-check.json)用于核对皮肤变形、毛发跟随和回到初始姿势的情况。

## 第四版照片校正

[修模前后对照与 Blender 转台](https://yty25.github.io/cat-companion/studies/form/) · [可编辑的 Blender 工程](source/companion-photo-fit.blend)

用新增照片 8 的正脸校准眼线、鼻头、耳根与面部花色。近景补充了嘴边的短毛，照片 5 与 9 用于颈圈、背部和尾巴。母版使用 Blender 原生毛发曲线，网页使用从同一毛流生成的轻量毛发面片。毛根以独立 UV 绑定到皮肤。正式动作骨架和步态尚待制作，当前站姿与绝对尺寸按照片估计。

[校正版变形测试](source/check_photo_fit.py)在临时骨架上移动前腿、后腿、头颈和尾巴，采样原生毛根的位移并检查皮肤自交。[查看测试结果](source/photo-fit-check.json)。

## 第三版模型

[下载可编辑的 Blender 工程](source/companion-standing.blend)。在 Blender 4.5.17 LTS 中制作，贴图已打包。皮肤采用中立站姿，肩胛、四肢、骨盆、颈部和尾巴共用连续的细分网格。两眼各自有独立球体，眼睑边缘属于面部网格。脸部花纹与背部毛色来自猫主人提供的局部照片，身体尺寸和侧脸深度为估算。

工程中的变形控制网格有 7,722 个顶点、7,558 个四边面。皮肤、耳朵、眼睛、胡须、肉垫和毛束保留了具名顶点组。毛束根部从皮肤插值得到权重。网页使用较低的细分级别；二进制 GLB 的网格数量、三角面数和 SHA-256 见 [模型元数据](public/models/cat-companion.json)。

### 变形验证

[测试脚本](source/check_deformation.py)记录了建模时使用的关节位置。它重新打开工程后可临时构建测试骨架，分别带动肩胛与前腿、后腿、头颈与尾巴，检查控制网格与细分网格是否自交，再将姿势复原。[检查结果](source/deformation-check.json)保留每个测试的网格与毛束位移。正式控制骨架、眨眼和行走等动作将在后续阶段制作；当前网页呼吸效果来自轻微缩放。

## 发布

推送 main 后，GitHub Actions 构建 dist 并部署到 GitHub Pages。Pages 设置使用 GitHub Actions 源。没有运行时密钥。
