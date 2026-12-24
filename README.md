# dajaria.com（第三版）

合肥得亚进出口贸易有限公司 · Hefei Dajaria Import & Export Trading Co., Ltd.

推送到 `main` 分支后，GitHub Pages 会在几分钟内自动更新 https://dajaria.com 。

| 文件 | 内容 |
|---|---|
| `index.html` | 首页，所有文字都在这里改 |
| `electric-screwdrivers/` · `battery-storage/` · `company/` | 产品页和公司信息页 |
| `404.html` | 找不到页面时显示 |
| `styles.css` · `script.js` | 样式；两地时间和导航高亮 |
| `assets/` | 标志、图标、地图、产品线描图、字体 |
| `brand/source/` | 标志、地图和线描图的生成脚本（不会发布到网站上） |

改了 `styles.css` 或 `script.js` 后，把 `index.html` 和 `404.html` 里的 `?v=4` 改成下一个数字，访客才会立即看到新样式。

**标志**：`logo.svg` 彩色，`logo-white.svg` 深色背景，`logo-black.svg` 和 `logo-white-mono.svg` 单色；`mark*.svg` 是不带文字的图形。
小于 32 像素时用 `favicon.svg`。

**颜色**：藏青 `#0E2238`，水面蓝 `#DCE8F1`，洋红 `#B0176A`（只用于航线、科克标记和询价按钮），深色背景上的洋红 `#F06AAE`。

**来源**：地图数据 Natural Earth（公有领域）；字体 Archivo（SIL OFL 1.1，许可证见 `assets/fonts/`）。地图有意不画国界。
