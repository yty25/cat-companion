# Window 40 · 毛发和轻量预览

本目录分别构建完整毛发数据与[可选轻量 GLB](../../../public/models/companion-window40.glb)。轻量模型使用 36,600 张毛片，主体皮肤为一级细分，两个角膜外层未单独导出。它和第 39 版共享几何、材质和图像，仅更新场景名及 `asset.extras`。其中 `blender_eyes` 记录母版的角膜反光、虹膜日光响应和五块窗板的平移量。通用 GLB 查看器不会自动应用这些参数，网页眼睛由单独的着色器呈现。完整网格由另一套导出程序生成。

## 完整毛发

`fur.py` 从二级细分皮肤上的三组曲线读取 546,291 根毛发，包含每根从毛根到毛尖的全部 5 个控制点，以及各点的半径。所有文件均无头，使用小端 Float32。空间单位为米，轴顺序为 Blender 的 X、Z、负 Y，与 glTF 一致。主毛层 509,091 根在前，右耳和左耳各 18,600 根依次在后。

- `companion-window40-fur.bin` 包含 2,731,455 组 XYZ 和半径，每组四个数。从第 43,703,280 字节偏移处起为每根毛的线性 RGBA，每组四个数。文件共 52,443,936 字节。
- `companion-window40-relax.bin` 按相同顺序记录每点三个坐标的位移，共 32,777,460 字节。该文件为重建时的完整数组，网页可使用无损稀疏表示传输。左眼设为 0.85、右眼设为 0.75 时，共 32,955 根毛发的 163,438 个点发生移动。全部中性坐标加上相应位移后与 Blender 逐点相同，半径和颜色保持不变。中间姿态使用线性插值。

[毛发核验记录](fur.json) 含每组的起始索引、半径范围、位移、文件长度和 SHA-256。数据保留原生控制点，网页的曲线插值、光照与抗锯齿仍可能和 Blender 渲染有差别。

## 离线重建

使用 Blender 4.5.17 LTS 和 Python 3.9 或更高版本，NumPy 使用 Blender 自带版本。保留本仓库的 `source/window40/fingerprints.py`、`source/silvertip39/web39/audit.json` 和 `public/models/companion-silvertip39` 对应的 GLB 与 JSON。在仓库根目录放入未改动的 [39 版母版](https://github.com/yty25/cat-companion/releases/download/silvertip39/companion-silvertip39.blend) 和 [40 版母版](https://github.com/yty25/cat-companion/releases/download/window40/companion-window40.blend)，保留原文件名，从根目录执行

```sh
BLENDER=blender python3 source/window40/web40/build.py
```

`BLENDER` 可改为 Blender 可执行文件路径。脚本禁用自动运行脚本，按顺序只读打开两份母版。核验通过后，轻量模型、同名说明文件、两份毛发数据和四份报告写入 `source/window40/web40/`，站点文件保持原样。

[母版记录](origin.json) 保存变更的材质指纹及眼部参数。[轻量模型记录](audit.json) 沿用已核验的 39 版几何和贴图统计。[兼容性记录](compatibility.json) 比对两个 GLB 的完整二进制区块与解析后的场景数据，并对照母版的局部顶点坐标集合和三角面数。除主体皮肤及单独的角膜外，另 31 个非毛发网格均通过这两项检查。
