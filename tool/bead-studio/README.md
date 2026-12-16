# 串珠配色室 · v1.0.0

先试手串配色，再按手围、珠径和松量估算用量。可以逐颗换色，最后拿到每种色号的用量和穿珠顺序。退出不自动保存，想留底可用系统截图。

## 下载哪个 ZIP？

- [上传用：bead-studio-minitool.zip](bead-studio-minitool.zip)。直接上传这个 ZIP；在电脑上试玩才需要先解压。
- [上架资料：bead-studio-listing.zip](bead-studio-listing.zip)。解压一次即可找到原上传包、[PUBLISH.md 填写单](listing/PUBLISH.md)、[图标](listing/icon.png)和[封面](listing/cover.jpg)。不要把资料包或 GitHub 的仓库总包上传。

## 先试玩：按这个步骤点

1. 下载上传用 ZIP 并解压，在 Chrome 或 Edge 双击打开解压目录根部的 `index.html`。首屏应显示「桃子乌龙」，共 24 颗。
2. 保持首颗选中，切到「海盐汽水」，再点颜色「青柠」。点「查看用料与串法」。预期第一颗色号为 **3**，总数仍是 **24**。
3. 点「继续调色」，在尺寸里把珠径从 8 mm 改到 6 mm，点「应用尺寸」。预期变为 **30** 颗；撤销回到 24。

等径圆珠估算，不含绳结、配件和实物误差，打结前先试戴。 [查看界面预览](preview.png)。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · 小工具](https://creator.xiaohongshu.com/new/red-app)，进入对应的小工具或新建。按[填写单](listing/PUBLISH.md)填类目、名称和权限。准备好原上传用 ZIP。
2. 在代码包区域选择原上传 ZIP，按当前页面操作进入模拟器预览。先重复上面的试玩步骤，再用该包的预览码在 Android 和 iOS 测试。核对尺寸页、逐颗换色、用料单与系统截图。不需要账号、网络或权限。
3. 确认页面和操作正确再决定是否提审。预览过程和网页字段以创服当前页面为准。开发自测不能替代登录后的创服或真机。

## 在本地复测（从仓库下载或克隆后的根目录运行）

仅试玩不需要 Python。复测需 Python 3、Playwright 和 Chromium，下面命令从仓库根目录运行（Windows 可把 `python3` 换成 `py -3`）。`build.py` 会在项目目录用源码重建 ZIP；若只想验收已下载的同级发布 ZIP，不要重建，直接运行 `verify.py`。

```sh
cd tool/bead-studio
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

可选：需要另装 Node.js 20+ / npm，仍从上面的项目目录运行。这个模拟器仅在本机回环地址提供测试资源，**不是**创服网页里的在线模拟器。

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```

Windows PowerShell：最后一行改用 `$env:SIM_NODE_MODULES = (Resolve-Path .qa/node_modules).Path; py -3 simulator.py`。

## 已测和待测

- 解包三个文件：根目录单一 `index.html`、相对引用的 `style.css` 和经典 `app.js`；无内联脚本、外链或依赖。共 7,604 字节，解压 19,485 字节。通过 unzip 及 CLI 0.2.2 所带 `@skillbuilder/minitool-core@0.1.8` 的本地 `inspectMiniToolFile` 校验；并非创服上传校验，未使用上传命令。SHA-256：`371e4c7c654ebbfba0e7e157bfdbb70774278a99be863eca7bc14ef2f3ed2817`。
- Acorn ES2017 解析；Chromium 143 断网触控，320×568、360×600、390×844、430×932、768×1024、844×390。验证 JS 关闭时的静态提示、逐颗编辑及环绕、配色切换、打乱守恒、撤销、取消、尺寸上下界、189 种尺寸估算组合、单色例外、用量与穿珠顺序。
- 基于 CLI 依赖 `@skillbuilder/miniapp-simulator@0.3.1` 在本机离线加载该 ZIP，切换主题、单颗编辑、用料单和尺寸调整已通过。**这不是登录后的创服模拟器，也未代替 iOS / Android 真机测试。** Chrome 61 仅作为语法与样式设计基线，未在该旧版内核实跑。

[官方离线 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。本次只补说明，原上传包和上架资料包未改动。
