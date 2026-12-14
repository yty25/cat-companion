# Cat Companion · 数字猫咪

独立的猫咪 3D 展示网站。使用 React、Three.js 和 Vite，不依赖摸鱼网站、账号或数据库。

网站：https://yty25.github.io/cat-companion/

手机拖动旋转、双指缩放；桌面可用鼠标、方向键和 + / −。支持重置视角、轻微呼吸与减少动态效果。WebGL 加载失败时显示同一模型的 Blender 实际渲染图并支持重试。

## 本地运行

```sh
npm ci
npm run dev
npm run build
```

Vite 基础路径为 `/cat-companion/`，本地开发请打开输出地址下的这个路径。

## 模型与限制

`public/models/cat-companion.glb` 是根据主人提供的六张照片，用 Blender 4.5.17 LTS 制作的第一版坐姿模型。约 187,577 三角面、8.6 MiB；元数据见相邻 JSON，PNG 是实际模型渲染。体重约 4.5 kg 来自主人的说明，坐姿总高约 49.5 cm 是建模假设。原始家庭照片不在本仓库。

这是照片参考重建，尚未达到一比一复刻。脸部比例、非对称花纹和毛发仍有差异。当前无变形骨架、走路或眨眼动画；轻微呼吸由网页整体缩放实现。

## 发布

推送 main 后，GitHub Actions 构建 dist 并部署到 GitHub Pages。Pages 设置使用 GitHub Actions 源。没有运行时密钥。
