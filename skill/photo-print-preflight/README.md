# 冲印别裁错 · v1.0.0

同一张照片，铺满相纸会裁掉多少？保留整张照片会留多宽的白边？输入原图像素、纸的实际宽高和可选的保护区，技能会列出两种方案的有效 PPI。能保住人脸、文字等指定区域时给裁切坐标，碰到冲突就明确说清。**不会读取或上传照片，也不代下单。**

依据 [Adobe 对打印像素密度的说明](https://helpx.adobe.com/photoshop/desktop/crop-resize-transform/resize-adjust-resolution/printed-image-resolution.html)及 [Mpix 关于纸面比例、裁切和额外吃边的公开说明](https://www.mpix.com/help/topics?id=3)。本技能不代表任何打印方的验收结果。

## 下载哪个 ZIP？

- [导入或上传：photo-print-preflight.zip](photo-print-preflight.zip)，这是 RED Skill，不是 H5 小工具。
- [上架资料包：photo-print-preflight-listing.zip](photo-print-preflight-listing.zip)，先解压一层，里面有上传 ZIP、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)与[封面](listing/cover.jpg)。外层资料包不直接上传。

## 先试一例：不上传图片

在支持 [Agent Skills](https://agentskills.io/specification) 的助手中导入技能 ZIP；只接收目录时先解压，再选包含 `SKILL.md` 与 `scripts/` 的那一级。新建对话，选用「冲印别裁错」，复制：

> 一张 3600×2700 像素的横向原图，想冲印到 152.4×101.6 mm，打印方要求最少 300 PPI。保护框左 300、上 350、右 3300、下 2550 像素，希望框离纸的四边至少 2 mm。请比较满版和保留整张照片：给出裁切窗口、白边和各自的有效 PPI。

**预期：**满版不是居中截取，而是要把窗口略向下移到 **x=0、y=198、宽 3600、高 2400 px**，有效 **600 PPI**；保留整张会在左右**各留约 8.47 mm**，有效 **675 PPI**。两种均可满足示例所填的框和阈值。再把保护框改为整个画面、边距改为 0，满版不应提供可执行坐标，保留整张仍可。

## 哪些要自己确认？

- 像素宽高以实际显示方向为准，纸面用打印方的实际毫米数。「6 寸」一类俗称不代填尺寸，不猜自动放大或吃边。
- 后景或主体由用户给保护框，左上起算，右/下边不含。没给框就不判主体安全；没给 PPI 门槛就只报计算值。
- 满版找精确符合比例的整像素框；无法整除时会明确说明，仍给完整留白方案，不擅自拉伸。白边/有效 PPI 展示保留两位小数，核对仍用精确值。相纸、色彩、出血和实际裁边需在打印方最后预览。**不用于证件照合规检查。**

## 在小红书创服预览（不提审）

打开[创服 RED Skill](https://creator.xiaohongshu.com/new/skill-hub)，按[填写单](listing/PUBLISH.md)填写名称及场景，上传内层 ZIP。若当前界面只接收目录，使用解压后的技能目录。先在允许导入自定义技能的助手或创服已有预览入口跑示例，再复测保护框冲突、缺少纸面尺寸和 PPI 的情况。以真实宿主是否能导入和执行脚本为准，不把本地成功写成创服成功。

## 本地复测

从仓库根目录进入技能目录，需 Python 3.9+ 标准库；Windows 可把 `python3` 换成 `py -3`。不需要账号、API 密钥或网络。

```sh
cd skill/photo-print-preflight
python3 verify.py
```

脚本会重建 ZIP 后再从解包目录测试。若只下载了内包，解压并进入含 `SKILL.md` 的目录，直接验证主样例：

```sh
python3 -I scripts/compare.py <<'JSON'
{"pixels":{"w":3600,"h":2700},"protect":[300,350,3300,2550],"paper":[{"id":"album","width_mm":"152.4","height_mm":"101.6","edge_mm":"2","min_ppi":"300"}]}
JSON
```

Windows PowerShell 可将 JSON 存成无 BOM 的 UTF-8 `sample.json`，用 `cmd /c "py -3 -I scripts/compare.py < sample.json"`。

## 已测和待测

- **62 个最终 ZIP 解包后的 CLI 用例**，覆盖尺寸等比、主体移位、保护区冲突、精确阈值、纸张旋转需重新输入、极小极大尺寸、无整比、错误类型和恶意路径。**640 组独立合成比对**，穷举裁切尺寸及放置坐标，并核对白边和分辨率。未使用真实照片。
- 主样例在拦截网络、外部进程和非运行时文件读写的环境中通过；源码、只含两文件的上传包与资料 ZIP 内包逐一核对。
- 通过 Agent Skills 格式检查和 `redskillhub-upload@1.0.6` [公开打包模块](https://unpkg.com/redskillhub-upload@1.0.6/cli/pack.mjs)离线重打包逐文件比对。上传内包 4,814 字节、解压 8,761 字节。SHA-256：`0dc69b15612e8adde78a40c80ac5297893218aecdcbf60bc93cf60aec3439abd`。
- **待验**：实际 RED Skill 宿主安装、模型召回及脚本调用，创服预览、提审、发布。无 H5 页面，不适用在线小工具模拟器和屏幕尺寸测试。没有代上传、提审或发布。
