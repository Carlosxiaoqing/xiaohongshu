# 一个字写三遍 · v1.0.0

在米字格里描写、临写、默写同一个字，再并排比较三份笔迹和示字。内置 10 个常用字；换字时暂存本次笔迹，刷新或关闭清空。

## 下载哪个 ZIP？

- [上传用：trace-recall-minitool.zip](trace-recall-minitool.zip)。直接上传这个 ZIP；在电脑上试玩才需要先解压。
- [上架资料：trace-recall-listing.zip](trace-recall-listing.zip)。解压一次即可找到原上传包、[PUBLISH.md 填写单](listing/PUBLISH.md)、[图标](listing/icon.png)和[封面](listing/cover.jpg)。不要把资料包或 GitHub 的仓库总包上传。

## 先试玩：按这个步骤点

1. 下载上传用 ZIP 并解压，在 Chrome 或 Edge 双击打开 `index.html`。预期米字格内有浅色「山」，笔数为 0。
2. 用鼠标按住拖动或手指在格内写三笔，点「撤销」，预期剩 **2 笔**。补回一笔进入临写，预期示字移到格外；完成后进入默写，预期隐藏示字和选字区。
3. 写完点「并排看三遍」，预期出现 **1 个示字和 3 份笔迹**。可换下一个字并返回，核对进度未丢；用系统截图留存。

示字采用设备字体，不识别笔迹，不教标准笔顺，也不自动评分。 [查看界面预览](preview.png)。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · 小工具](https://creator.xiaohongshu.com/new/red-app)，进入对应的小工具或新建。按[填写单](listing/PUBLISH.md)填类目、名称和权限。准备好原上传用 ZIP。
2. 在代码包区域选择原上传 ZIP，按当前页面操作进入模拟器预览。先重复上面的试玩步骤，再用该包的预览码在 Android 和 iOS 测试。本工具使用 Canvas，按[官方图形稳定性自检](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/webgl-boundaries)用同一 ZIP 在 Android 真机检查手写与滚动、切后台约 10 秒后恢复、旋屏及反复进出对照页；iOS 也要验触控与字体。
3. 确认页面和操作正确再决定是否提审。预览过程和网页字段以创服当前页面为准。开发自测不能替代登录后的创服或真机。

## 在本地复测（从仓库下载或克隆后的根目录运行）

仅试玩不需要 Python。复测需 Python 3、Playwright 和 Chromium，下面命令从仓库根目录运行（Windows 可把 `python3` 换成 `py -3`）。`build.py` 会在项目目录用源码重建 ZIP；若只想验收已下载的同级发布 ZIP，不要重建，直接运行 `verify.py`。

```sh
cd tool/trace-recall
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

- [离线 ZIP](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip) 共 5,060 字节，解压 11,899 字节，根目录仅含 index.html、style.css 和 app.js。SHA-256：`727592ec7d446359770778acb2c6176659d51f53fa54907c6e1f7de9a51afe02`。通过 @skillbuilder/minitool-core 0.1.8 本地包校验、Acorn ES2017 语法检查、源文件与解压文件逐项比对。
- Chromium 143 断网实跑 ZIP，320×568、360×600、390×844、430×932、768×1024、844×390；检查连续划线、单点触控、撤销、清空、示字显隐、三幅画布像素、换字隔离、刷新重置。另验 10 字切换、64 笔上限、无脚本提示、禁用 PointerEvent 后触屏和鼠标兼容路径。
- 在本地 @skillbuilder/miniapp-simulator 0.3.1 实载 ZIP，触控通过三阶段、对照页与换字。不能代替用户真机验收。

[官方离线 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)。本次只补说明，原上传包和上架资料包未改动。
