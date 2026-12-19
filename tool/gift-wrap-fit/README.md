# 礼物纸够不够 · v1.0.0

包装到一半纸不够，常常差在一个方向而不是总面积。填入长方盒的长宽高和纸张两边，工具会比较两种折口朝向；可以试着把纸转 90°，看各边分别还差多少。**只做尺寸估算，裁前用实物试折。**

## 下载哪个 ZIP？

- [上传用：gift-wrap-fit-minitool.zip](gift-wrap-fit-minitool.zip)。上传时保留原 ZIP，电脑试玩时解压并打开顶层 `index.html`。
- [上架资料包（先解压）：gift-wrap-fit-listing.zip](gift-wrap-fit-listing.zip)。包含同一个上传 ZIP、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)和[封面](listing/cover.jpg)。外层不能当代码包上传。

## 先试玩：换个方向，纸就够了

1. 点「恢复示例」：盒子 **20 × 12 × 6 cm**，纸张横边 **42 cm**、竖边 **30 cm**，搭接留 **3 cm**，每端额外加量 **0 cm**。
2. 勾选「允许纸转 90°」，点「算一算」。预期「这张纸够用」，按纸张**原横边 × 原竖边**裁 **39 × 28 cm**，分别余 3 cm 和 2 cm；拿裁下的纸转向后再包。
3. 取消「允许纸转 90°」并重算，预期所需 **28 × 39 cm**，原竖边差 **9 cm**。切换「折口留在盒宽两端」可看另一种包法。
4. 测到完全贴边时多留一点操作余地。将盒高填为文字，或将搭接填 0.4，会就地标出不合规的字段，旧排法隐藏。

[界面预览](preview.png)

## 计算口径

所有尺寸只允许到 0.1 cm。盒各边 1–150 cm；纸各边 1–300 cm；搭接 0.5–20 cm；每端额外余量 0–20 cm。保持盒子的原顶面朝上，不翻盒。每种朝向分别计算：

- 绕圈边 = 2 ×（被绕的盒底边 + 盒高）+ 搭接余量。
- 折口边 = 折口之间的盒底边 + 两端余量；每端按盒高的 2/3 向上取整到 1 mm，再加用户给的额外余量。
- 先选放得下的裁法；两者都放不下时，优先选两边总短缺较少的裁法。并列时依次看裁纸面积与是否需要转纸。这只是两种直包的比较，不求全局最省纸。

参考 [Hallmark 的直包测量和折口做法](https://ideas.hallmark.com/articles/gift-wrapping-ideas/how-to-wrap-a-present/)及[原创包装教程的常规型礼盒说明](https://k.sina.cn/article_6962908730_19f058e3a00100mfcd.html)。不算斜包、拼纸、圆盒、软袋、纸材厚度或图案方向。纸较硬、盒角突出、图案有上下时，尤其要先对齐试折。网页不使用照片、账号或本地存储，刷新回示例。

## 在小红书预览（不提审）

打开[创服小工具](https://creator.xiaohongshu.com/new/red-app)，按[填写单](listing/PUBLISH.md)选择「实用工具」和「不需要权限」，上传内层 ZIP，用同一包在创服及 Android、iOS 真机测试。另确认数字键盘、长宽标签、安全区、横竖屏和重算。**未替创作者上传、提审或发布，也没有安卓/iOS 真机结果。**

## 本地复测

从仓库根目录运行，需 Python 3。Playwright 与 Chromium 只供开发自测，不进入上传包。Windows 将 `python3` 改为 `py -3`。只复测原 ZIP 时，跳过第一行打包命令 `python3 build.py`。

```sh
cd tool/gift-wrap-fit
python3 build.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

可选本地模拟器（Node.js 20+；只在本机回环地址运行）。Windows PowerShell：最后一行改用 `$env:SIM_NODE_MODULES = (Resolve-Path .qa/node_modules).Path; py -3 simulator.py`。

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```

## 已测和待测

- 最终上传 ZIP 实际解包，用 Chromium 143 断网测试 **7 个视口**：320×568、360×640、390×844、430×932、768×1024、844×390、1280×800，覆盖触控、鼠标、左右换向、精确够用、只差 1 mm、错误后重算和不启用脚本时的首屏。
- **427 组尺寸**用独立枚举比对两种折口与纸面方向、余量进位、缺口及图示；另测 11 个错误输入。
- 拦截宿主接口、网络、浏览器存储、定位、媒体和剪贴板后仍可操作；按[12 月 22 日权限校验通知](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/notice-permission-check)核对，无需要声明的调用。不使用 Canvas/WebGL。
- 通过 ES2017、`@skillbuilder/minitool-core@0.1.8` 本地 ZIP 校验、`@skillbuilder/miniapp-simulator@0.3.1` 实际加载与触控。**这些不是创服在线模拟器或真机结果。**
- [官方 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。内包 5,693 字节；解压 12,755 字节；只有 `index.html`、`style.css`、`app.js`。SHA-256：`12e414f6ea6cf645445201f30f8ca7879770c812f554a1206781547153d5c42b`。
