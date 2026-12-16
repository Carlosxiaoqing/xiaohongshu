# 咕噜小怪兽 · 消除

一款叠牌消除小游戏。点没有被压住的怪兽，把它放入托盘；托盘凑齐 3 只同款就会消掉。包内还实现了闯关、每日挑战、音效和排行榜界面。排行榜依赖小红书客户端与发布设置，本地网页不显示线上成绩。

## 下载哪个 ZIP？

- [原版上传包：gulu-monsters-minitool.zip](gulu-monsters-minitool.zip)。保留仓库原文件；平台是否接受当前原包，尚未在后台确认。
- [上架填写说明](PUBLISH.md)与原包同级。本历史项目未找到独立上架资料 ZIP、图标、封面或历史审核记录，**不用其他工具的资料替代**。

## 先试玩：按这个步骤点

以下是按包内界面与规则整理的**建议验收步骤**，不是历史运行结果。

1. 从可信的原仓库下载后解压，在支持 Canvas 的 Chrome、Edge 或 Safari 打开解压目录的 `index.html`，手机操作可放到官方预览中测试。预期出现「咕噜小怪兽」、「开始闯关」和「每日挑战」等入口。
2. 点「开始闯关」，选择「糖果工坊」的第一关；如弹出引导，点「知道啦」。预期出现叠放的怪兽牌、托盘与提示。
3. 依实际布局凑齐 3 只可点的同款怪兽。预期同款三张牌从托盘消失。若某张发灰被压住，先移除盖在上面的牌。预览请使用普通试玩成绩，不需要真实身份资料。
4. 单独测试「暂停」后继续、设置中关闭音效，以及浏览器里打开「排行榜」的提示。普通浏览器预期提示需在小红书小工具内打开，不应把无榜单数据当作普通闯关失败。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · 小工具](https://creator.xiaohongshu.com/new/red-app)，已有项目先确认原名称、类目、版本和能力设置。需要时参考[上架填写说明](PUBLISH.md)。
2. 使用原版上传包进入预览。如当前检查器拒绝包体，不改文件或绕过提示，先按[当前 ZIP 规范](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip)核对报错；本版只有原包，没有重建源工程。
3. 用同一 ZIP 在创服模拟器及 Android/iOS 真机重复上述试玩，单独验证宿主安全区、弱网、音效和返回前台。它用 Canvas，需按[图形稳定性自检](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/webgl-boundaries)测切后台和反复进出。
4. 排行榜要另行确认是否启用，且可能提交单局成绩。只预览基础玩法时不要打开额外权限；本次未做线上排行榜测试，也未提审或发布。

## 在本地复测（从仓库下载或克隆后的根目录运行）

仓库只有历史 ZIP，无可确认的自动化测试脚本。以下只检查文件，不运行游戏代码。需终端内有 `unzip`；Windows 也可用系统解压工具查看内部清单，然后用 PowerShell 的 `Get-FileHash -Algorithm SHA256 .\gulu-monsters-minitool.zip` 检查已下载的包。

```sh
cd tool/gulu-monsters
unzip -l gulu-monsters-minitool.zip
unzip -t gulu-monsters-minitool.zip
shasum -a 256 gulu-monsters-minitool.zip
```

需试运行时，在核对可信来源后用普通浏览器打开解压后的 HTML，按上面示例测试；无需安装 npm 或把 HTML 当成小红书上传文件。

## 已测和待测

本次已核对 ZIP 完整性、入口和内部相对路径：`index.html`、`gamekit.js`、`platform.js`、`game.js` 均在根目录。SHA-256：`5c8690ba55d85a8cc65d5ae5c6bcd1d2ba98830a57f7ccf522bffb733a25fad2`。

本次静态检查未执行包内脚本。没有历史自动化运行记录；实际游戏、创服模拟器、安卓/iOS 真机及平台是否接受原 ZIP 都仍待测。包的静态首页只有背景与脚本入口，是否符合当前官方对 JS 启动前界面的要求需另验。本次只补文档，未改历史 ZIP。
