# 几点开火 · v1.0.0

有灶眼、有烤箱，但人手只有一个，两道菜看着能同时做，真排起来可能冲突。把菜谱中你确认的耗时、谁在操作、用哪件设备和最晚上桌时间给技能，它会排出**不会抢同一资源**的一张表；排不下时说清是哪类限制。

这个技能只做排程。不会给食材定熟度、温度和烹饪用时，不会开火、叫设备或设置闹钟。用户仍须按菜谱和设备要求看护。参考[家宴备菜时间表的公开讨论](https://post.smzdm.com/p/aqrm6m0k/)，不按热搜名次或聚合数据冒充平台验证。

## 下载哪个 ZIP？

- [导入或上传：when-to-start-cooking.zip](when-to-start-cooking.zip)。这是 RED Skill，不是用浏览器打开的小工具。
- [上架资料包（先解压）：when-to-start-cooking-listing.zip](when-to-start-cooking-listing.zip)。里面有同一上传 ZIP、[PUBLISH.md 填写单](listing/PUBLISH.md)、[图标](listing/icon.png)与[封面](listing/cover.jpg)。**只上传内包**，不要传整个仓库或资料包。

## 先试用：导入后复制这句话

1. 在支持 [Agent Skills](https://agentskills.io/specification) 的助手里导入技能 ZIP。若只支持目录，先解压，选择含 `SKILL.md` 和 `scripts/` 的那一级目录。模型不会运行脚本时，可先验证澄清和手算；较复杂的示例用下方本地命令复核。
2. 新建对话并选用「几点开火」，复制这段话：

> 2027 年 2 月 6 日 19:00 上桌，18:15 就能开始。1 人，1 个烤箱和 1 个灶眼。备料占人手 10 分钟，之后烤箱阶段占烤箱 25 分钟，不全程独占人手，仍按设备说明看护。备料后拌汁用人手 5 分钟，接着炒菜占人和灶眼 10 分钟，最早 18:38 开始。烤箱阶段和炒菜都结束后，用人手摆盘 5 分钟。怎么排？

**预期：**一份可行表是 18:20–18:30 备料，18:30–18:55 烤箱，18:40–18:45 拌汁，18:45–18:55 炒菜，18:55–19:00 摆盘。重叠步骤没有占用同一资源、后续步骤不提前开始即可，不要求模型复刻表格外观。

再试两例：一口灶的两个步骤分别要 20 分钟、总窗口只有 30 分钟，应指出灶眼缺 10 分钟；只说「四菜一汤，晚上七点吃」应追问工序时长和设备，不猜具体菜熟的时间。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · RED Skill](https://creator.xiaohongshu.com/new/skill-hub)，按[填写单](listing/PUBLISH.md)填中文名、英文 ID 与当前场景标签。
2. 选择内层技能 ZIP；若要求目录，解压后选择含 `SKILL.md` 的那一级。如果账号界面提供实际预览，在预览重复上面的三例；否则先在支持导入的助手验收，勿把本地脚本通过当作创服通过。
3. 确认不同技能不会被误召回，复核脚本是否可用。真实验收、协议、版本和是否提交由创作者判断。本次未在登录后的助手或创服上传、提审、发布。

## 本地复测

从仓库根目录运行，需 Python 3.9+，标准库即可，不用联网、API 密钥或登录。Windows 用 `py -3` 替换 `python3`。

```sh
cd skill/when-to-start-cooking
python3 verify.py
```

该脚本重建 ZIP，再解压到临时目录验证。如只下载了发布内包，解压后在同一层执行：

```sh
python3 -I scripts/schedule.py <<'JSON'
{"start":"2027-02-06 18:15","serve":"2027-02-06 19:00","resources":["cook","stove","oven"],"tasks":[{"id":"prep","min":10,"uses":["cook"],"after":[]},{"id":"roast","min":25,"uses":["oven"],"after":["prep"]},{"id":"sauce","min":5,"uses":["cook"],"after":["prep"]},{"id":"stir","min":10,"uses":["cook","stove"],"after":["sauce"],"earliest":"2027-02-06 18:38"},{"id":"plate","min":5,"uses":["cook"],"after":["stir","roast"]}]}
JSON
```

Windows PowerShell：将 JSON 保存为不带 BOM 的 UTF-8 `sample.json`，再执行 `cmd /c "py -3 -I scripts/schedule.py < sample.json"`。

## 已测和待测

- **52 次真实 CLI 调用**均从最终内包解压运行。覆盖主流程、共享资源冲突、不同资源并行、时间窗口、跨年/闰年、1 分钟和 360 分钟边界、9 步边界，以及错误日期、循环依赖、未知资源、字段缺失、重复 JSON 字段、超大输入等。
- **640 组小规模随机例**由独立穷举真值校验可解性，并反验解里的冲突与依赖。额外强制触发搜索上限，正确返回「未定」，没有误报「无解」。这是可行表，不宣称是最优排程。
- 审计运行中，禁用网络、外部子进程、非运行时文件读取及写入，原包主流程仍通过。无访问账号、通讯录、相册、定位、浏览器或云存储需求。
- [Agent Skills](https://agentskills.io/specification) 格式及 `redskillhub-upload@1.0.6` [本地打包模块](https://unpkg.com/redskillhub-upload@1.0.6/cli/pack.mjs) 重打包逐文件一致。内包 5,515 字节，解压 10,899 字节，SHA-256：`d2b6995f434cc4880f26dbef5fe8b87b465439c23758fe98d1bb951bbfd6ae0d`。
- **待验：**真实小红书宿主的导入、自然语言调用和平台审核。RED Skill 无 H5 页面，不适用小工具模拟器与屏幕适配测试。
