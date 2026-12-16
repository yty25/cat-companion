# 第 38 版可旋转模型

[下载 GLB](../../../public/models/companion-helix38.glb) · [文件说明](../../../public/models/companion-helix38.json) · [Blender 原工程](https://github.com/yty25/cat-companion/releases/tag/helix38)

轻量模型保留站姿、耳廓、浅粉鼻尖和唇沟颜色。网页的 `Relax` 同时控制眼睑、两侧泪线、长须和毛片。轻量模型只有一组联动表情，完整闭眼、全身骨架和动作片段尚未制作。视线、瞳孔和反光由站内着色器近似呈现，通用 GLB 查看器无法还原这些效果。鼻头毛孔与毛发细节请看 Blender 工程。

## 导出与验证

使用 Blender 4.5.17 LTS、Python 3.9 以上版本、NumPy 和 Pillow。保留本仓库的 `source/chin30/web30`、`source/glass33/web33`、`source/helix38/fingerprints.py` 及 `public/models/companion-glass33.glb`。将 [第 30 版](https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend)、[第 33 版](https://github.com/yty25/cat-companion/releases/download/glass33/companion-glass33.blend)、[第 38 版](https://github.com/yty25/cat-companion/releases/download/helix38/companion-helix38.blend) 的中性站姿母版放在项目根目录，在根目录执行

```sh
BLENDER=blender python3 source/helix38/web38/build.py companion-helix38.blend
```

环境变量 `BLENDER` 可设为本机 Blender 的可执行文件路径。脚本在本目录的临时文件夹中顺序打开三份工程，至多使用两条渲染线程，并禁用自动运行脚本。验证通过后，GLB、同名 JSON 与三份报告写入本目录。源工程和站点文件不会改写。

第 30 版提供随机取样顺序。第 33 版提供固定的眉须取样及对照。实际毛色、几何和表情来自第 38 版。导出时用中性值和左眼 0.85、右眼 0.75 的放松值记录形变。网页在这两种姿势间线性插值，好奇表情则向反方向延伸少许。两侧泪线在放松位置与原工程的顶点位移一致，中间值没有逐段复刻 Blender 的八个驱动器。

- [来源核验](origin.json)包括 546,291 根毛发、双眼和角膜的 383 个节点、耳廓与泪线结构。导出只读取已有模型和公开资源，不需要参考照片。
- [结构核验](audit.json)记录了 33 个网格、256,704 个三角形和五个同名形变。13 张内嵌纹理与已知纹理逐字节核对，GLB 不含外部资源地址。
- [与第 33 版对比](compatibility.json)沿用 36,600 束毛片的编号和纹理坐标。位移超过 1 微米的有 2,552 束耳毛和 1,460 束其他毛发，1,409 束的编码颜色有变化。鼻尖和唇沟共 5,761 个顶点的颜色已与原工程核对。以上尺寸由模型坐标换算。

GLB 共 25,092,224 字节，SHA-256 为 `e1dbfc7e6d3a464c6301ac930ac14ec5734030837ab00aa882106d1d9769a175`。
