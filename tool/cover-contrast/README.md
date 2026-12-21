# 封面看得清吗 · v1.0.0

封面在编辑器里看着清楚，缩小以后小字可能糊在底色里。输入文字色和纯底色，先试读大图与缩略图，再看这对颜色的对比度。小字不够时，可以试用另一个文字色，底色不动。不上传封面，不读取个人照片。

## 下载哪个 ZIP？

- [上传用：cover-contrast-minitool.zip](cover-contrast-minitool.zip)。小红书上传选原 ZIP，电脑试玩才解压并打开根目录 `index.html`。
- [上架资料包：cover-contrast-listing.zip](cover-contrast-listing.zip)。先解压，里面有原上传包、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)、[封面](listing/cover.jpg)。外层不是代码包。

## 先试玩：1 分钟验收

1. 下载内包解压，在 Chrome 或 Edge 打开 `index.html`，可断网。点「雾绿小字」；文字 **#657E72**，背景 **#E8EFE7**。显示约 **3.751∶1**，达到大字参考线，没有达到普通文字参考线。
2. 点「看缩略图」，标题缩小，对比度不变。点击「用这个色」，文字改为 **#5A7065**，底色保持。预期约 **4.551∶1**，达到普通文字参考线。
3. 点「灰字边界」，预期 **#777777** 对 **#FFFFFF** 约 **4.478∶1**，不能算通过 4.5。点「黑白参考」，预期 **21∶1**，交换字底后不变。
4. 输入透明色 `#fff8`，应提示要填 3 或 6 位，并隐藏计算结果；改回 `#fff` 可恢复。可在上方试排文字，刷新恢复示例。

[界面预览](preview.png)

## 对比怎么判？

用 [W3C WCAG 2.2 对比度最低标准](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)的不透明 sRGB 亮度公式，普通文字参考 4.5∶1、大字参考 3∶1，**不先把数值四舍五入再判**。WCAG 的大字还有字号和粗细要求（如普通 18 pt 或粗体 14 pt，跨文字系统另有等效大小的考虑）；封面标题不一定符合，也不以本工具「看缩略图」作认证。

只比较两种不透明纯色；不评估照片底图、渐变、透明、压缩、字重、实际展示字号或整张图的无障碍合规。缩略图是示意，不是小红书实际尺寸。调色建议只在文字色向黑/白两条混合线中找最近的过线候选，不是遍历全色域，也不保证品牌色相完全不动。设计示例可参阅 [Adobe 的社交图文可读性指南](https://www.adobe.com/express/learn/blog/design-tips-for-social-media-graphics)。

## 在小红书预览（不提审）

在[创服小工具](https://creator.xiaohongshu.com/new/red-app)选「实用工具」和「不需要权限」，按[填写单](listing/PUBLISH.md)上传内层 ZIP，再使用创服模拟器与 Android/iOS 真机验收。重点测数字或英文字母键盘、滚动、缩略图按钮、误输恢复和换色。未代在创服上传、提审或发布，真机待验。

## 本地复测

从仓库根目录运行，需 Python 3。打包仅需标准库；开发自测使用 Playwright 与 Chromium。Windows 将 `python3` 换成 `py -3`。复测下载原内包时可跳过打包命令。

```sh
cd tool/cover-contrast
python3 build.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

可选本地模拟器（Node.js 20+，只在本机回环地址提供测试资源）：

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```

Windows PowerShell 最后一行改用 `$env:SIM_NODE_MODULES = (Resolve-Path .qa/node_modules).Path; py -3 simulator.py`。

## 已测和待测

- **最终内包解包**实测 Chromium 143 断网 7 个视口（320×568、360×640、390×844、430×932、768×1024、844×390、1280×800）。覆盖触控/鼠标、缩小、互换、应用字色、非法输入、试排文字按纯文本显示、刷新、无脚本降级。
- 与独立计算比对 **566 组颜色**及建议最低 RGB 距离，另测 **13 个错误值**。边界 `#77795A` 对白底显示 4.500∶1，原值约 4.499704，依旧正确判定未达 4.5。
- 禁用网络、宿主接口、浏览器存储、定位、媒体和剪贴板后仍可运行；核对[12 月 22 日权限升级说明](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/notice-permission-check)，不需要声明额外权限。不使用 Canvas 或 WebGL。
- 通过 Acorn ES2017、`@skillbuilder/minitool-core@0.1.8` 本地 ZIP 校验及 `@skillbuilder/miniapp-simulator@0.3.1` 本地加载与触控。未在创服在线环境或 Android/iOS 实机验收。
- [官方上传 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。内包 5,094 字节，展开 11,198 字节，根目录只有 `index.html`、`style.css`、`app.js`。SHA-256：`072a8fe4a11045c548d6252d56f0c82931b4ba2cd4f85dea938434e560e43d79`。
