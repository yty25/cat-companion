# Chin 30 网页模型

从第 30 版 Blender 站姿母版离线生成单个 GLB。导出只在内存中处理网格和毛发。不会渲染、保存母版或联网。构建会覆盖本目录下的同名产物。

## 构建

使用 Blender 4.5.17 LTS 及其内置 glTF 导出器。独立检查需要已装有 NumPy 和 Pillow 的 Python 3。将 `companion-chin30.blend` 放在本目录的上一级。进入本目录运行

```sh
sh build.sh
```

也可以指定 Blender 和 Python 可执行文件、母版及可选的 Silk 27 网页模型。相对路径以本目录为基准。

```sh
BLENDER=blender PYTHON=python3 sh build.sh ../companion-chin30.blend ../companion-silk27.glb
```

- `check_master.py` 检查母版摘要、初始姿势、眼部 21 项材质参数以及 `fit.json` 中 2,384 根颈毛的编号与坐标摘要。母版旁若有同版 `excursions.npz`，会额外比对修正量和毛根。
- `web_coat.py` 从 546,291 根身体和耳部毛发中按固定种子抽取 36,600 束，每束用两片四边形近似。`morph_web.py` 对同一批毛发、皮肤和眉须烘焙联动的 `Relax` 形变。
- `edge_sampling.py` 设置纵向贴图边界及眼睑颜色。`seal.py` 直接采用母版打包纹理的原始字节。
- `audit.py` 在导出后检查模型结构、顶点索引、形变、内嵌图片与 `textures.json` 中 13 个已知纹理摘要。检查排除外部资源地址及本机路径。构建无需参考原照。

## 核验

`companion-chin30.json` 是网页元数据。`origin.json` 记录母版检查，`audit.json` 记录 GLB 检查。比较 Silk 27 时还会写入 `compatibility.json`，核对节点、材质、形变命名、眼心位置、眼部 UV、毛片 UV 顺序与内嵌纹理。可对现有 GLB 单独运行检查。

```sh
python3 audit.py --silk ../companion-silk27.glb
```

本次 GLB 共 25,031,944 字节、33 个网格、256,704 个三角面。SHA-256 为 `569ee8aaa3f4d7dbe7bfdf2781466336499d7ece249e7dfbe48f60693ad7acea`。对应母版 SHA-256 为 `ae980cff352818a2cf0c27943a835704a0173ec1a224fb3ae84ddc46ed939adb`。

浏览器中的眼睑松弛由三个网格共用的单通道预设联动。视线、瞳孔变化和角膜反光还需配套查看器。实时表现会与 Blender 原生毛发和材质有差异。模型不含动作片段，检查范围不含浏览器画面。
