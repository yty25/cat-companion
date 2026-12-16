# 第 39 版可旋转模型

[下载 GLB](../../../public/models/companion-silvertip39.glb) · [文件说明](../../../public/models/companion-silvertip39.json) · [Blender 工程](https://github.com/yty25/cat-companion/releases/tag/silvertip39)

这一版调整了下颌与胸前围脖的毛流。网页仍沿用第 38 版的 36,600 张毛片，便于从同一视角比较。每张毛片只保留两段弯曲，毛尖、眼部反光和鼻头毛孔以 Blender 工程为准。网页的 `Relax` 联动眼睑、左右泪线、长须和毛发，仅支持部分放松。工程尚无全身骨架和动作片段。

## 本地重建

使用 Blender 4.5.17 LTS、Python 3.9 以上版本、NumPy 和 Pillow。保留仓库中的 `source/chin30/web30`、`source/glass33/web33`、`source/helix38/web38`、`source/helix38/fingerprints.py`、`source/silvertip39/ruff.json` 和 `public/models/companion-helix38.glb`。将 [第 30 版](https://github.com/yty25/cat-companion/releases/download/chin30/companion-chin30.blend)、[第 38 版](https://github.com/yty25/cat-companion/releases/download/helix38/companion-helix38.blend)、[第 39 版](https://github.com/yty25/cat-companion/releases/download/silvertip39/companion-silvertip39.blend) 中性站姿母版按原文件名放在仓库根目录，在根目录执行

```sh
BLENDER=blender python3 source/silvertip39/web39/build.py companion-silvertip39.blend
```

环境变量 `BLENDER` 可改为本机 Blender 可执行文件路径。脚本在临时目录中依次打开三份工程，禁用自动运行脚本。第 30 版固定取样顺序，第 38 版提供对照，第 39 版提供要导出的几何、材质和表情。验证通过后，模型、同名 JSON 和三份报告写入 `source/silvertip39/web39`。脚本不会改写母版或替换网站上的模型。

## 核验记录

- [来源核验](origin.json) 记录母版校验值、主毛层变动数量、毛根和第一段的位置检查。
- [模型核验](audit.json) 记录三角面数、13 张内嵌纹理、外部引用数及五个网格的放松形变幅度。
- [与第 38 版对比](compatibility.json) 比对 32 个非毛发网格、所有材质和纹理、鼻唇顶点颜色、眼睑与泪线形变、毛片编号及移动范围。毛发部分按抽取编号核验，只有清单中的毛发允许变化。

第 39 版调整了 50,748 根主毛层曲线，其中 5,061 根被网页抽中。原工程每根曲线的前两个控制点保持原位。网页导出会按毛尖方向重新计算整张毛片的宽度与朝向，顶点编号也可能改变，因此对比按三角面的绘制顺序进行。五个网格的放松位移与第 38 版逐项相同。调整过的毛片在放松时没有位置变化，导出器重计算法线所带来的微小残差已单独记录在对比报告中。
