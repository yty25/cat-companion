# Glass 33 网页模型

第 33 版站姿轻量模型与第 32 版使用相同的网格结构、材质和眼部 UV。可在原预览器中替换模型，保留眼睑控制。GLB 中的 13 张内嵌纹理和眼球材质保持不变。虹膜纤维、瞳孔与角膜反光依赖网页的实时着色器，通用 GLB 查看器无法复现 Blender 材质。

## 离线复现

需要 Blender 4.5.17 LTS、Python 3、NumPy 和 Pillow。保留仓库中的 `source/chin30/web30/`、`source/glass33/sweep.json`、本目录的三个 Python 文件及 `public/models/companion-lace32.glb`。将同名的三个中立站姿母版放在项目根目录。

- [第 30 版](https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend)用于恢复 36,600 个原始抽样编号和毛片朝向的随机序列。导出前仅替换眉弓的 17 个名额。
- [第 32 版](https://github.com/yty25/cat-companion/releases/download/lace32/companion-lace32.blend)用于逐根比对控制点和毛色。
- [第 33 版](https://github.com/yty25/cat-companion/releases/download/glass33/companion-glass33.blend)提供实际位置、颜色和眼睑形变。

在项目根目录执行以下命令。可把 `BLENDER` 的值换成本机 Blender 的绝对路径。

```sh
BLENDER=blender python3 source/glass33/web33/build.py companion-glass33.blend \
  --chin-master companion-chin30.blend --lace-master companion-lace32.blend
```

`--shared` 和 `--lace` 可另行指定第 30 版导出脚本目录与第 32 版 GLB 文件。脚本在本目录下的临时文件夹中构建。通过核验后更新 `companion-glass33.glb`、`companion-glass33.json` 和三份报告。无需原照片或重新生成母版。若 `source/glass33/brows.npy` 存在，会额外比对改动编号。

## 核验结果

- [母版记录](origin.json)核对双眼和角膜的 44 项输入、13 张打包纹理及中立姿态。逐根比对得出 67 根眉须和 33,569 根胸毛移动，9,233 根眉区毛发变色。所有毛根及第一个自由控制点保持原位。胸毛仅修改末两点，包含编号 415074、100355、309599。
- [文件检查](audit.json)核对顶点、三角形、形变、内嵌纹理和外部地址。网页上皮肤、长须和毛片共享一个 `Relax` 通道，无全身骨架和动作片段。
- [与第 32 版对比](compatibility.json)确认 32 个非毛片网格的位置、索引与形变位移保持一致。36,600 束中，3,908 束胸毛和 18 束长眉须至少有一个顶点移动超过 1 微米。333 束的编码后颜色改变，其中 316 束保留了相同毛发编号，另 17 束采用新的眉须编号。3,521 束耳毛的位置与毛色保持一致。

## 眉须取样

原先按毛长和部位加权抽样时，只抽中 67 根改动长眉须中的 1 根。为保留两侧眉弓的走向，正面画面左侧抽换 8 束、右侧抽换 9 束，最终每侧各 9 束。替换采用同侧、毛根最大间距约 3.54 毫米的短毛名额。替入的毛片中段宽度为 0.47 至 0.77 毫米，这是带透明纹理的整片宽度。每束的毛色、弯曲形状与眼睑运动仍取自母版。数值按模型坐标换算。

`compatibility.json` 中 `replaced_brow_slots` 的三列依次为绘制位置、原短毛编号、实际导出的眉须编号，均从 0 开始。其余 36,583 个位置沿用原编号。眼睑形变下的毛片最大位移为 4.030 毫米。

本版共 256,704 个三角形，25,031,948 字节，比第 32 版小 224 字节。

| 文件 | SHA-256 |
| --- | --- |
| companion-glass33.glb | `882702a683692dfeb008f04b47204cbe133358c7ade1ef4d0fd0ce18cbf13feb` |
| companion-glass33.blend | `050122927706794c68abef3813111953948984789df078c65ad6747665b8d3b7` |
