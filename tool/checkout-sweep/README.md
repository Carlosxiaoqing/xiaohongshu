# 退房再看一眼 · v1.0.0

退房前沿床边、书桌、浴室、衣柜、收纳处、门口六处核对行李。基础 18 项，可叠加出差、亲子和摄影场景，最多 24 项；刷新或关页后清空勾选。

## 下载哪个 ZIP？

- [上传用：checkout-sweep-minitool.zip](checkout-sweep-minitool.zip)。直接上传这个 ZIP；在电脑上试玩才需要先解压。
- [上架资料：checkout-sweep-listing.zip](checkout-sweep-listing.zip)。解压一次即可找到原上传包、[PUBLISH.md 填写单](listing/PUBLISH.md)、[图标](listing/icon.png)和[封面](listing/cover.jpg)。不要把资料包或 GitHub 的仓库总包上传。

## 先试玩：按这个步骤点

1. 下载上传用 ZIP 并解压，在 Chrome 或 Edge 双击打开 `index.html`。预期有六处分区和 **0 / 18 项**。
2. 点「出差」→「书桌」，勾选「电脑、鼠标、电源与扩展坞」。预期显示 **1 / 20 项**。
3. 选中全部场景后，预期总数为 24；点「重新检查」再点「继续上次检查」，勾选保留。确认「清空勾选」只清除已选项，不清除场景。

这是人工检查提示，不会探测物品；不适用的项目确认后也可勾选。 [查看界面预览](preview.png)。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · 小工具](https://creator.xiaohongshu.com/new/red-app)，进入对应的小工具或新建。按[填写单](listing/PUBLISH.md)填类目、名称和权限。准备好原上传用 ZIP。
2. 在代码包区域选择原上传 ZIP，按当前页面操作进入模拟器预览。先重复上面的试玩步骤，再用该包的预览码在 Android 和 iOS 测试。检查「下一处」能否回到仍有遗漏的区域，以及状态随场景增减是否正确。
3. 确认页面和操作正确再决定是否提审。预览过程和网页字段以创服当前页面为准。开发自测不能替代登录后的创服或真机。

## 在本地复测（从仓库下载或克隆后的根目录运行）

仅试玩不需要 Python。复测需 Python 3、Playwright 和 Chromium，下面命令从仓库根目录运行（Windows 可把 `python3` 换成 `py -3`）。`build.py` 会在项目目录用源码重建 ZIP；若只想验收已下载的同级发布 ZIP，不要重建，直接运行 `verify.py`。

```sh
cd tool/checkout-sweep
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

- 解压比对源文件，单一入口与离线资源检查，ZIP 5,994 字节，解压共 14,305 字节，SHA-256：`e73ea05ea8a8d419905882d5777c266d0ca0afbdfbed2a867ca56320751f84b6`。通过 [H5 离线包规则](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)对应的本地检查和 @skillbuilder/minitool-core 0.1.8 的 inspectMiniToolFile 校验、Acorn ES2017 语法检查。
- Chromium 143 离线实跑 ZIP。320×568、360×600、390×844、430×932、768×1024、844×390 六种视口各测 8 种场景组合，核对计数、进度条、跳区、复选、取消清空、重置、回看、场景增减、刷新重置；另测关闭 JS 的降级提示。
- @skillbuilder/miniapp-simulator 0.3.1 在本地加载实际 ZIP 后触控切场景、勾选、跳转通过。不是在线创服模拟器、Android 或 iOS 真机验收。未上传、提审或上架。

[官方离线 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。本次只补说明，原上传包和上架资料包未改动。
