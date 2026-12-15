# 串珠配色室 · v1.0.0

[上架资料包（先解压）](./bead-studio-listing.zip) · [名称、简介与权限](./listing/PUBLISH.md) · [图标](./listing/icon.png) · [封面](./listing/cover.jpg)

[下载小工具 ZIP](./bead-studio-minitool.zip) · [界面预览](./preview.png)

![桃子乌龙手串在手机上的预览](./preview.png)

买珠子前先试色：点一颗，换颜色，自动移到下一颗；按手腕尺寸预估用量。完成后，按用料单上每行的色号顺序就可以开始串珠了。

- 4 套色板、每套 5 色，换色板会保留排法；打乱只改变顺序，支持撤销最近 60 步。
- 手围 12–22 cm、三种松量、6/8/10 mm 圆珠。按中心线周长计算：总颗数 = ⌈10 × (手围 cm + 松量 cm) / 珠径 mm + π⌉。例如 15 cm 手围、1 cm 松量、8 mm 珠径，备 24 颗。**仅为等径圆珠估算**，不计间隙、绳结、配件和实物误差，打结前请试戴。数量变动时会提前注明末尾增减。
- 不需要账号、网络、定位、相册或剪贴板权限；退出不保留设计，用系统截图保存用料单。
- 灵感来自[手作与首饰互动的公开案例](https://finance.sina.cn/stock/jdts/2026-11-07/detail-inixvwak8452482.d.html?cid=76993&node_id=76993&vt=4)，设计独立实现，并不复刻已有游戏。

## 交付与验收

上传的是本目录的 **bead-studio-minitool.zip**，不是整个 GitHub 仓库，也不是含测试脚本的文件夹。

1. 在[小红书创作服务平台](https://creator.xiaohongshu.com/new/red-app)进入「小工具」，按照当次上传页指示选择 ZIP；若平台要求特定版本的改写口令，以当次页面为准。
2. 用同一个包分别在创服模拟器和 Android、iOS 真机验收。首次应见「桃子乌龙 · 24 颗」。点「海盐汽水」，点「青柠」，选中位置应到第 2 颗。查看用料单，第一颗色号为 3，总数仍是 24。
3. 返回调色，改成 6 mm 后应用，变为 30 颗；撤销恢复 24。断网重新预览；检查顶部宿主按钮不遮挡、底部能滑到用料单，试着截图留存。
4. 验收无误后由创作者自行填写介绍、上传配图并决定是否提交审核。**未代上传、未提审、未发布。**

[ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip) · [兼容要求](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-compatibility) · [资源规则](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/capability-resource-loading)

## 已完成的自测

- 解包三个文件：根目录单一 `index.html`、相对引用的 `style.css` 和经典 `app.js`；无内联脚本、外链或依赖。共 7,604 字节，解压 19,485 字节。通过 unzip 及 CLI 0.2.2 所带 `@skillbuilder/minitool-core@0.1.8` 的本地 `inspectMiniToolFile` 校验；并非创服上传校验，未使用上传命令。SHA-256：`371e4c7c654ebbfba0e7e157bfdbb70774278a99be863eca7bc14ef2f3ed2817`。
- Acorn ES2017 解析；Chromium 143 断网触控，320×568、360×600、390×844、430×932、768×1024、844×390。验证 JS 关闭时的静态提示、逐颗编辑及环绕、配色切换、打乱守恒、撤销、取消、尺寸上下界、189 种尺寸估算组合、单色例外、用量与穿珠顺序。
- 基于 CLI 依赖 `@skillbuilder/miniapp-simulator@0.3.1` 在本机离线加载该 ZIP，切换主题、单颗编辑、用料单和尺寸调整已通过。**这不是登录后的创服模拟器，也未代替 iOS / Android 真机测试。** Chrome 61 仅作为语法与样式设计基线，未在该旧版内核实跑。

## 复测

在当前目录使用 Python 3。打包只依赖标准库，浏览器测试另需安装 Playwright 及 Chromium（也可设置 CHROME_BIN 指向本地 Chromium）。

```sh
python3 build.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

可选：模拟器本地验收（另需 npm；脚本仅在本机回环地址临时提供模拟器、测试页和 ZIP）。

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```
