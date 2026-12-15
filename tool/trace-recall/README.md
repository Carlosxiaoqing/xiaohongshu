# 一个字写三遍 · v1.0.0

[上架资料包（先解压）](./trace-recall-listing.zip) · [填写单](./listing/PUBLISH.md) · [上传用 ZIP](./trace-recall-minitool.zip) · [图标](./listing/icon.png) · [封面](./listing/cover.jpg)

![手写练习首屏](./preview.png)

同一个字，描得还可以，离开示字会写成什么样？在手机上用手指写三遍，并排回看结构与留白。灵感来自[练字打卡者的脱帖困扰](https://post.smzdm.com/p/a03q0kzz/)，不是实时榜单数据。

1. **描写**：顺着米字格中的浅色字练习。
2. **临写**：示字移到格外，与自己的笔迹分开。
3. **默写**：隐藏示字和选字区，凭记忆写完后并排查看三遍笔迹。可随时点上方阶段切换，也可以回到前两阶段换字。

内置山、水、风、月、花、云、松、春、日、木。每个字每个阶段独立存储当前页面的笔迹，换字不丢本轮进度；全部有笔迹的字带圆点。每格最多 64 笔，每笔至多 640 个采样点，移出画布即收笔。可逐笔撤销，清空只影响当前格。不提供笔顺纠正、识别、评分、自动分享或长期存储。截图请用系统功能，退出或刷新进度重置。

## 上传与自测

在[小红书创服](https://creator.xiaohongshu.com/new/red-app)选择「学习知识」和「不需要权限」，上传内层 **trace-recall-minitool.zip**。按[填写单](listing/PUBLISH.md)核对模拟器与 iOS、Android 真机手写体验及字体。未在登录后的创服预览、提审或上架。

- [离线 ZIP](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip) 共 5,060 字节，解压 11,899 字节，根目录仅含 index.html、style.css 和 app.js。SHA-256：`727592ec7d446359770778acb2c6176659d51f53fa54907c6e1f7de9a51afe02`。通过 @skillbuilder/minitool-core 0.1.8 本地包校验、Acorn ES2017 语法检查、源文件与解压文件逐项比对。
- Chromium 143 断网实跑 ZIP，320×568、360×600、390×844、430×932、768×1024、844×390；检查连续划线、单点触控、撤销、清空、示字显隐、三幅画布像素、换字隔离、刷新重置。另验 10 字切换、64 笔上限、无脚本提示、禁用 PointerEvent 后触屏和鼠标兼容路径。
- 在本地 @skillbuilder/miniapp-simulator 0.3.1 实载 ZIP，触控通过三阶段、对照页与换字。不能代替用户真机验收。

## 本地复测

打包仅需 Python 3 标准库。浏览器测试需 Playwright 和 Chromium，可用 CHROME_BIN 指向已安装的 Chromium。

```sh
python3 build.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 verify.py
```

模拟器检查（可选，安装后测试仅在本机回环地址提供静态文件）：

```sh
npm install --prefix .qa --ignore-scripts @skillbuilder/miniapp-simulator@0.3.1 jszip@3.10.1
SIM_NODE_MODULES="$PWD/.qa/node_modules" python3 simulator.py
```
