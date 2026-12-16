# 第 40 版完整网格

[下载 GLB](../../../public/models/companion-window40-full.glb) · [几何及贴图核验记录](full.json)

此文件包含 Blender 母版中 Feline 集合启用渲染的全部 34 个网格，共 304,440 个三角面。皮肤和双耳各采用二级渲染细分，保留两套 UV、眼睑、泪线、两层独立角膜、胡须、肉垫与鼻唇顶点色。12 张网格贴图从母版内嵌数据逐字节复制。隐藏的旧版毛片及其纹理不参与导出。毛发曲线由网页单独加载，单独打开本文件只能看到网格。

坐标以米为单位，采用 Blender 的 X、Z、负 Y，保持原始位置。Relax 通道从中性姿势插值到左眼 0.85、右眼 0.75 的试摆，含皮肤、长须和双侧泪线的逐点位移与法线变化。它只覆盖一组联动表情。角膜保留透明独立表面，眼部反射和瞳孔变化由网页补充。标准 glTF 材质近似了 Cycles 的程序着色。

## 重建

使用 Blender 4.5.17 LTS。将[第 40 版中性母版](https://github.com/yty25/cat-companion/releases/download/window40/companion-window40.blend)放在仓库根目录，在该目录运行

```sh
blender -b --factory-startup --disable-autoexec -t 3 companion-window40.blend --python-exit-code 1 -P source/window40/mesh40/build.py
```

脚本只读母版，在脚本旁生成 GLB 和 full.json。写入前按三角面逐角核对位置、法线、UV、顶点色和表情位移，并比对贴图摘要。网站公开文件需要另行同步。
