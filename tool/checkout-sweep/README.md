# 退房再看一眼 · v1.0.0

[上架资料包（先解压）](./checkout-sweep-listing.zip) · [填写单](./listing/PUBLISH.md) · [上传用 ZIP](./checkout-sweep-minitool.zip) · [图标](./listing/icon.png) · [封面](./listing/cover.jpg)

![退房核对清单界面](./preview.png)

给正在酒店打包、出门前只想再看一眼的人。在房间里按位置走一圈，比站在门口回忆整份行李清单更容易操作。

- 床边、书桌、浴室、衣柜、收纳处、门口各 3 项。可叠加出差、亲子、摄影场景，各增加 2 项，共 18–24 项。
- 点位置直接跳转，或点底部按钮前往下一处待查位置。未查完的位置会一直显示剩余数量。不适用的项目确认后也可勾选。
- 临时关闭场景会隐藏对应项，再次开启可恢复本轮勾选。重新检查可保留场景并清空勾选，刷新或关闭则清空全部进度。
- 无账号、网络、存储、定位、头像昵称或其他平台权限。清单只是核对辅助，不检测实际物品。
- 场景参考[酒店退房时的检查建议](https://post.smzdm.com/p/a0vnxpmw/)和[小红书退房话题观察](https://www.thepaper.cn/newsDetail_forward_33684348)，原创实现，不代表小工具下载量排名。

## 真机验收

进入[小红书小工具创服](https://creator.xiaohongshu.com/new/red-app)，按[填写单](./listing/PUBLISH.md)选「实用工具」和「不需要权限」，上传内层 **checkout-sweep-minitool.zip**，核对预览、场景和跨位置跳转，测试通过后再决定是否提交。图标和封面不在运行包内。

## 已完成的开发自测

- 解压比对源文件，单一入口与离线资源检查，ZIP 5,994 字节，解压共 14,305 字节，SHA-256：`e73ea05ea8a8d419905882d5777c266d0ca0afbdfbed2a867ca56320751f84b6`。通过 [H5 离线包规则](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)对应的本地检查和 @skillbuilder/minitool-core 0.1.8 的 inspectMiniToolFile 校验、Acorn ES2017 语法检查。
- Chromium 143 离线实跑 ZIP。320×568、360×600、390×844、430×932、768×1024、844×390 六种视口各测 8 种场景组合，核对计数、进度条、跳区、复选、取消清空、重置、回看、场景增减、刷新重置；另测关闭 JS 的降级提示。
- @skillbuilder/miniapp-simulator 0.3.1 在本地加载实际 ZIP 后触控切场景、勾选、跳转通过。不是在线创服模拟器、Android 或 iOS 真机验收。未上传、提审或上架。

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
