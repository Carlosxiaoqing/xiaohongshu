# 相框卡纸怎么算

给矩形照片、画稿或海报装框时，输入**卡纸实际外尺寸**和**纸画实际尺寸**，先看开窗和四条边，再决定居中还是让下边宽一些。不上传照片、不需要账号或联网。与「冲印别裁错」不同：后者算冲印裁切和像素，此工具按实物尺寸算装裱时卡纸遮住的部分。

## 下载和试用

- [内层代码包：frame-mat-fit-minitool.zip](frame-mat-fit-minitool.zip)，上传到小红书**小工具**，不要传到 RED Skill。
- [上架资料包](frame-mat-fit-listing.zip)先解压一层，内含相同的代码包、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)、[封面](listing/cover.jpg)。
- [离线预览截图](preview.png)仅展示本地测试效果，不是上线截图。

在本地解压**代码包**，直接打开同目录的 `index.html`。点「试填示例」：

| 卡纸宽×高 | 纸画宽×高 | 每边压住 | 下边多留 |
| --- | --- | --- | --- |
| 240 × 300 mm | 160 × 220 mm | 3 mm | 8 mm |

预期：**开窗 154 × 214 mm，左 43、上 39、右 43、下 47 mm**。从外左上角，向右 43 mm、向下 39 mm 是窗口左上角。换「下边多留」为 0，上下各 43 mm；改为 80.1 mm 超出纸画能上移的范围，旧结果应隐藏。

### 量尺口径

- 用毫米，宽高按实际摆放的方向。装在相框中时，量框**背面卡纸实际坐入的内槽**，再按实物和安装余量确定卡纸外尺寸；不要抄玻璃前侧可见宽高、相框商品外框尺寸或模板标称尺寸。工具不代定裁切公差。
- 「每边压住」是真实四边均被卡纸覆盖的宽度，正面可见宽、高各减两倍压边；「下边多留」是下边减上边，并不是另外给下边单独多压住照片。矩形纸画随开窗垂直移动；即使窗口在卡纸内、只要纸画本身会上移超出上缘，也报错。
- 输入到 0.1 mm，输出保留半个 0.1 mm，不截断 43.05 之类的值。卡纸、纸画宽高 0.1–2000 mm；均匀压边 0.1–100 mm；底边加量 0–2000 mm 且不得超过剩余高度，均有几何限制。支持全角数字和全角小数点，不支持 `1/8`、逗号或厘米混填。
- 示意图不是裁切模板。固定强度、倒角、框沿遮挡、画芯/背板厚度、签名边、保存贵重原件的方法，均不能靠该工具判断。遇到照片或画芯铺满外缘会提示未留余量，而不会自动替你改变尺寸。

公开参考：[American Frame 量尺与卡纸开窗说明](https://www.americanframe.com/resources/how-to/measuring-art)、[Logan 的矩形卡纸量尺说明](https://www.logangraphic.com/learning-center/complete-picture-framing-guide/measuring-mats.php/cutting-arch-mat.php)。两者说明背槽与可见窗不同，以及压住纸边后的尺寸关系；各店建议的压边可以不同。本工具的 3 mm 是合成样例，不是默认施工标准或下载排名。

## 创服验收

按[填写单](listing/PUBLISH.md)操作。在[小工具入口](https://creator.xiaohongshu.com/new/red-app)按官方当前的页面口令做上传前适配；用同一版 ZIP 在创服模拟器预览，再分别扫码测 Android/iOS，检查输入键盘、屏幕边缘、示例、失败恢复和无授权弹窗。若实际上传包改过就重测。创服在线模拟器、真实设备和发布结果均**未验证**；没有代上传、提审或上架。对应小红书[打包验收](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)、[跨端适配](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-compatibility)及[权限公告](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/notice-permission-check)：本工具无权限和高级能力调用。

## 本地复测

从仓库根目录进入目录，先测现有内层 ZIP；只有重建时才执行 build.py。环境为 Python 3、Playwright 与可用 Chromium；可选安装 Node 20+。

    cd tool/frame-mat-fit
    python3 -m pip install playwright
    python3 -m playwright install chromium
    python3 -u verify.py
    # 如需比对重建物，仅此步骤会生成／覆盖内层 ZIP：
    python3 build.py

系统另有 Chromium 可通过环境变量 `CHROME_BIN` 指定绝对路径。`verify.py` 从最终 ZIP 解压，核对 CRC 和每个发布文件，对实际入口运行离线测试：7 个视口、732 组精确几何用例（409 组有效、323 组拒绝）、15 种非法输入、断开脚本的静态说明，以及联网、存储、授权访问拦截。仅为本地模拟测试。

如要用小红书公开模拟器依赖及结构预检（仅本地，不用登录）：

    npm install --prefix /tmp/red-frame-qa --no-audit --ignore-scripts acorn@8 @skillbuilder/minitool-core@0.1.8 @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
    export SIM_NODE_MODULES=/tmp/red-frame-qa/node_modules
    node -e "const p=process.env.SIM_NODE_MODULES; require(p+'/acorn').parse(require('fs').readFileSync('src/app.js','utf8'),{ecmaVersion:2017}); require(p+'/@skillbuilder/minitool-core/lib/utils/project-validator.js').inspectMiniToolFile('frame-mat-fit-minitool.zip','pkg').then(({format,size,sha256})=>console.log({format,size,sha256})).catch(e=>{console.error(e.message);process.exit(1)})"
    python3 -u simulator.py

模拟器脚本只在环回地址测试实际 ZIP。发布包里只有 HTML、CSS 和 JS 离线资产，不运行 Python 或 Node，也无第三方 SDK；Python、Chromium 和 npm 依赖仅供开发检查。不含 Canvas/WebGL。`make_listing.py` 只生成上架用图片和外层资料包，需要 Pillow 和 Noto CJK 字体，不改代码包。
