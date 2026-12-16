# 第 42 版完整网页模型

[网格与贴图](../../../public/models/companion-prism42-full.glb) · [全量毛发](../../../public/models/companion-window40-fur.bin) · [新版毛色](../../../public/models/companion-prism42-tints.bin) · [共用数据核验](compatibility.json)

网页把网格、毛发、光照和眼睑位移组合起来。单独打开 GLB 只能看到网格。虹膜的颜色来自母版内嵌贴图，日光响应、反光和追视由网页着色器控制。

## 重建

在仓库根目录放入第 42 版中性站姿母版，保留 public/models 下第 40 版的完整网格、毛发、光照和位移四个文件。使用 Blender 4.5.17 LTS 从仓库根目录运行

```sh
blender -b --factory-startup --disable-autoexec -t 3 companion-prism42.blend --python-exit-code 1 -P source/prism42/export/build.py
```

如需另设位置，MODELS 指向第 40 版四个文件所在目录，OUTPUT_DIR 指向独立的输出目录，INPUT_SHA256 可指定母版校验值。默认在本目录生成两份模型文件及三份核验记录。脚本读取原工程，逐项核验后写入输出目录，保留网站目录原样。

## 核验范围

- [完整网格](full.json) 保留 34 个可见网格、304,440 个三角面和 12 张内嵌贴图。按三角面顶点逐项比对中性与放松时的位置、法线，核对两套 UV 和顶点色。贴图直接取自母版压缩数据。
- [毛发](fur.json) 共 546,291 根。文件使用小端 Float32，先存每根的五组 XYZ 和半径，随后从字节偏移 43,703,280 开始存每根一组线性 RGBA。坐标为 Blender 的 X、Z、负 Y，单位米。记录中的 relax 是核验过程中暂存的完整位移，脚本退出后仅保留校验值与统计。
- 网页沿用 [第 40 版光照](../../../public/models/companion-window40-light.bin) 和 [眼睑位移](../../../public/models/companion-window40-motion.bin)。核对所有控制点位置及半径与光照计算时一致。将稀疏位移还原后，逐点对照左眼 0.85、右眼 0.75 的放松表情，核对 32,955 根发生移动的毛发及其余静止毛发。

## 网页毛色

在上述命令后运行 `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/prism42/export/tints.py`。本次仅改变 1,845 根毛的 RGB。网页沿用全部第 40 版毛发数据，并在显示前按索引写入新颜色。每条记录为小端 Uint32 索引及三个小端 Float32 通道，共 16 字节。核验将全部记录写回旧缓冲区，要求 52,443,936 字节与单独导出的新文件逐字节相同。网页只需另加载 29,520 字节毛色。
