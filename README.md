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

## 模型与限制

第二版坐姿模型使用 Blender 4.5.17 LTS 制作。头胸背使用连续曲面，眼窝、口鼻和脚趾随曲面塑形。第 3 张照片提供正面的眼罩、白斑和胸毛，第 5 张提供后颈与背毛纹理。毛束和胡须随模型一起旋转。公开文件包含猫的局部纹理，原始家庭照片保存在本地。

`public/models/cat-companion.glb` 内含 17 个网格、217,244 个三角面和 9 张嵌入图像，约 9.0 MiB。相邻的 JSON 记录尺寸假设与文件校验值。PNG 预览来自 Blender，接触阴影由同一模型烘焙。

主人提供的体重约为 4.5 kg。模型坐姿从脚底至耳毛顶端约 49.8 cm，属于估算。侧脸深度和被长毛遮住的身体结构来自照片推断。浏览器使用带透明纹理的毛片显示长毛，当前仅提供静态坐姿，呼吸由网页轻微缩放实现。

## 发布

推送 main 后，GitHub Actions 构建 dist 并部署到 GitHub Pages。Pages 设置使用 GitHub Actions 源。没有运行时密钥。
