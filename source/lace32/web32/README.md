# Lace 32 网页模型

从第 32 版 Blender 站姿母版导出网页用的轻量模型。第 30 版母版负责复现当时选中的毛发编号和毛片方向，第 32 版提供实际位置、颜色和眼睑形变。这样可以在前后版本中比对同一束毛发，修改眉毛不会改变尾巴的随机取样。

## 离线构建

需要 Blender 4.5.17 LTS、Python 3、NumPy 和 Pillow。保留仓库中的 `source/chin30/web30/` 和 `public/models/companion-chin30.glb`。将[第 30 版站姿母版](https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend)以及[第 32 版站姿母版](https://github.com/yty25/cat-companion/releases/download/lace32/companion-lace32.blend)分别放在项目根目录。然后在项目根目录执行

```sh
BLENDER=blender python3 source/lace32/web32/build.py companion-lace32.blend --chin-master companion-chin30.blend
```

如有需要，`BLENDER` 可指定 Blender 可执行文件的绝对路径，`--shared` 和 `--chin` 可另行指定第 30 版导出脚本目录及 GLB 文件。构建在本目录下的临时文件夹里进行，校验通过后更新 `companion-lace32.glb`、`companion-lace32.json` 和三份报告。不会保存母版或修改旧版导出脚本。

## 核对范围

- [母版记录](origin.json)核对 13 张已打包纹理、虹膜与角膜参数、颈部 2,384 根毛发的控制点以及中立眼睑姿态。
- [结构检查](audit.json)检查网格、三角形、形变索引、所有内嵌纹理和外部地址。浏览器中皮肤、眉须和毛片共享一个 `Relax` 通道。实际注视方向、瞳孔和高光由网页着色器控制，无法用通用 GLB 查看器完整复现。
- [跨版本对比](compatibility.json)检查 36,600 束毛发的抽样顺序、未改动的毛片顶点与眼睑位移、其余 32 个网格的位置及眼部 UV。与第 30 版相比，1,905 束毛片至少有一个顶点移动超过 1 微米，2,796 束毛片改变了颜色，二者可重叠。3,521 束耳毛的位置和颜色均保持一致。数值来自模型坐标。

本次导出有 256,704 个三角形，共 25,032,172 字节。GLB 的 SHA-256 为 `394212ae86650e29c719fcbe095a7f9d92319318ab154a1d580d397e16f1ec79`，母版的 SHA-256 为 `2e55ecd7abbd25302893cf33e2f6ee78a30637d6dd5cdbf6139f55f63b5522cc`。实时毛片与原生毛发的密度不同，模型只包含站姿与局部眼睑形变，未包含动作片段。
