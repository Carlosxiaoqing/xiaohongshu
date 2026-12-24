# 手账月历怎么画

手画月历时，别先固定画五行。输入公历年月和每页计划留出的日期行数，比较周一、周日开头分别要画几行。工具会标出 **1 日落笔的位置、最后一天在哪一格、哪些日期超出这页**。

[内层小工具代码 ZIP](month-grid-fit-minitool.zip) · [上架资料 ZIP](month-grid-fit-listing.zip) · [填写单](listing/PUBLISH.md) · [离线预览图](preview.png)

## 直接试用

1. 下载并解压**内层代码 ZIP**，用浏览器打开同级 `index.html`。页面默认用本机今天的年月，也可手填。
2. 点「试用示例」：**2026 年 11 月**，默认周一起、留 5 行。1 日在第 1 行第 7 列，30 日在第 6 行第 1 列，只有 30 日写不下。
3. 点「周日」，**5 行刚好**，1 日改在第 1 列；把预留从 5 行改为 4 行，**29–30 日**超出。输入 2027 年 2 月并选周一起，**4 行**足够；2028 年 2 月则有 29 天。
4. 横竖屏和键盘都可操作。年份限 1900–2199，可用全角数字。输入越界时隐藏旧结果；还可用箭头跨年切换上/下个月。

日期行不含星期标题行；表格只画实际需要的 4–6 行，即使纸上较宽裕也不会臆造月份日期。仅做公历排格，不含农历、节日、调休、事件与提醒。没有账户或权限依赖；「本机本月」仅取设备当前年月，不读取手机日历或地理位置。

场景来源：[Bullet Journal 的月记方法](https://bulletjournal.com/blogs/faq/what-is-the-bullet-journal-method)、[月面布局实例](https://bulletjournal.com/blogs/bulletjournalist/show-tell-3/)。本工具是自绘七列月历排格辅助，不是原日志样式的复制。公历闰年按[美国海军天文台说明](https://aa.usno.navy.mil/faq/leap_years)，两种周起点参考 [timeanddate](https://www.timeanddate.com/date/week-numbers.html)。不主张平台热度或排名。

## 上传与验收

- 想拿齐文件请先解压**上架资料 ZIP**，里面有完全一致的内层代码 ZIP、填写单、[图标](listing/icon.png)和[封面](listing/cover.jpg)。不要把整个资料 ZIP 当程序包提交。
- 在[创服小工具页](https://creator.xiaohongshu.com/new/red-app)按当次提供的完整改写口令做最后适配（[官方容器说明](https://miniapp-sandbox.xiaohongshu.com/minitool/doc)）。如果改了产物，用**实际要上传的那一份**再验收。作者可先在创服模拟器试上面的四步，再用 Android、iOS 扫码，检查换周首、溢出行、软键盘、安全区及无权限弹窗。开发未登录、未上传、未提审、未发布；在线模拟器和两端真机均**未验证**。
- [打包规格](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)、[兼容性](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-compatibility)和[权限公告](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/notice-permission-check)：本工具无需权限，未使用 Canvas/WebGL、端能力、远程资源或本地存储。

## 复测开发版本

在仓库根目录，先跑已经交付的代码包。Python 3/Playwright/Chromium 仅供本地测试，用户打开小工具不需要安装。

    cd tool/month-grid-fit
    python3 -m pip install playwright
    python3 -m playwright install chromium
    python3 -u verify.py

也可用环境变量 `CHROME_BIN` 指定已经安装的 Chromium。回归从最终 ZIP 解包，运行 7 个离线视口、1900–2199 年的 7,200 个实际月历布局，逐格与 Python 公历对照。另测 12 个错误输入、4 个模拟时区下的「本机本月」、跨年、闰年、四/五/六行预留、无脚本说明，以及无联网、存储或授权调用。

可选运行小红书公开依赖的**本地模拟器**，不是登录后的在线创服预览（包内应用本身不含这些依赖）：

    npm install --prefix /tmp/xhs-month-qa --no-audit --ignore-scripts acorn@8 @skillbuilder/minitool-core@0.1.8 @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
    export SIM_NODE_MODULES=/tmp/xhs-month-qa/node_modules
    node -e "const p=process.env.SIM_NODE_MODULES;require(p+'/acorn').parse(require('fs').readFileSync('src/app.js','utf8'),{ecmaVersion:2017});require(p+'/@skillbuilder/minitool-core/lib/utils/project-validator.js').inspectMiniToolFile('month-grid-fit-minitool.zip','pkg').then(({format,size,sha256})=>console.log({format,size,sha256})).catch(e=>{console.error(e.message);process.exit(1)})"
    python3 -u simulator.py

需要重建时才运行 `python3 build.py`（会重建内层代码包）。`python3 make_listing.py` 用 Pillow 和 Noto CJK 字体生成图标、封面和外层资料包，不改内层。
