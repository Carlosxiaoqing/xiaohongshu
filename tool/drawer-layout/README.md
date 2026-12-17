# 抽屉摆一摆 · v1.0.0

抽屉量过了，盒子能放几只？填入**抽屉净尺寸**和**同款盒子最大外径**，看看只顺放、转 90° 或混着摆各是什么结果，并用平面图复核。支持盒间留缝和四边边距，不要求上传照片或登录。场景参考[抽屉尺寸测量的公开讨论](https://post.smzdm.com/p/apqwrkz0/)和 [The Container Store 的抽屉组织指南](https://www.containerstore.com/s/kitchen/getting-started-drawer-organization/Fairview/12y)。

## 下载哪个 ZIP？

- [正式上传：drawer-layout-minitool.zip](drawer-layout-minitool.zip)。在创服上传原 ZIP；在电脑上试玩才先解压。
- [上架资料包：drawer-layout-listing.zip](drawer-layout-listing.zip)。解压一层后包含原上传 ZIP、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)、[封面](listing/cover.jpg)。不上传外层资料包或仓库整包。

## 先试玩：1 分钟验收

1. 下载并解压内包，在有 JavaScript 的 Chrome 或 Edge 打开顶层 `index.html`，无需联网。
2. 点击「用示例尺寸」。核对抽屉 **40 × 32 cm**，盒子 **12 × 8 cm**，盒间间隙 **0.5 cm**，每边边距 **0 cm**，允许旋转。预期「排出 **10** 只」，图上是 2 排每排 3 只顺放，加 1 排 4 只转向。
3. 取消「允许转 90°」，点「算一算」，预期只剩 **9** 只。把边距改为 5 cm 并重新算，应剩 **4** 只。输入文字、负数或过细小数会在对应输入框报错。
4. 要换成自己的抽屉，请量最窄可用内宽和内深，盒子包含把手与加宽边。这里不测净高、开口、转角或抽拉空间；购买前用实物尺寸核对。

[界面预览](preview.png)

## 排法能保证什么？

尺寸换算成整毫米，尺寸范围 1–200 cm；边距和间隙均为 0–5 cm，最多一位小数。先扣除四边边距，盒间留缝只算在相邻盒之间。枚举水平整排和竖直整列，取两类里最多的方案，可在一类方案中混合两个朝向。**不是任意拼图的全局最优求解**，不处理多款混排、叠放或斜放。超过 200 只时只画整块分区，数字照常计算，不创建海量图元。数据不存盘，刷新回示例。

## 在小红书预览（不提审）

在[创服小工具](https://creator.xiaohongshu.com/new/red-app)选择内层上传 ZIP，按[上架填写单](listing/PUBLISH.md)填「实用工具」和「不需要权限」。打开官方预览，按上述例子核对 10、9、4 三个结果，扫码用同一 ZIP 在 Android 和 iOS 实测尺寸键盘、折叠/旋屏、页面滚动和重算。未代在创服操作。

## 本地复测

从仓库根目录运行。打包只需要 Python 3 标准库；浏览器复测需 Playwright 和 Chromium。Windows 可将 `python3` 换为 `py -3`。只验原包时跳过 `build.py`，保留下载包不变。

```sh
cd tool/drawer-layout
python3 build.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

可选本地模拟器（Node.js 20+），仅在本机回环地址加载测试 ZIP。Windows 用 `$env:SIM_NODE_MODULES = (Resolve-Path .qa/node_modules).Path; py -3 simulator.py` 代替最后一行。

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```

## 已测和待测

- 最终 ZIP 实际解压在 Chromium 143 断网测试 320×568、360×640、390×844、430×932、768×1024、844×390、1280×800。逐一测输入、触控/鼠标、错误回退、无解提示、尺寸刚好等于可用空间、样例重置及关脚本降级。不使用浏览器存储、定位或媒体权限，测试期间只发本地读取，无外链请求。
- 同一个解压后的页面以 **427 组尺寸**对照独立枚举，验证数量、边距、间隙、旋转方向和画框不重叠；包括 200 × 200 cm 摆 1 cm 盒子的 40,000 只压力例，以及 11 个异常输入。
- 通过 Acorn ES2017、`@skillbuilder/minitool-core@0.1.8` 的 ZIP 校验及 `@skillbuilder/miniapp-simulator@0.3.1` 本地加载。模拟器实测切换旋转、报错和重置。不是创服在线模拟器，也没有 Android、iOS 真机数据。
- [官方 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。内包 6,362 字节、展开 14,184 字节，只有 `index.html`、`app.js`、`style.css`。SHA-256：`ff81e00373b28ba28ac8d9855848d37fad39305872f04a58ca0c91ed2bda46ed`。未在小红书上传、提审或发布。
