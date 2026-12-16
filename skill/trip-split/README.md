# 这笔谁来分 · v1.0.0

给出每笔实付、付款人、这笔费用的分摊人，以及谁已经向谁还过钱。技能会核对消费、分摊、零头与个人净额，给出结算草案。不替任何人转钱或发收款信息。

## 下载哪个 ZIP？

- [导入或上传用：trip-split.zip](trip-split.zip)。这是 **RED Skill**，不能按小工具的 H5 页面打开。
- [上架资料：trip-split-listing.zip](trip-split-listing.zip)。解压一次可得到技能 ZIP、[PUBLISH.md 填写单](listing/PUBLISH.md)、[备选图标](listing/icon.png)与[备选封面](listing/cover.jpg)。外层资料包不上传。

## 先试用：导入后复制这句话

1. 在支持 [Agent Skills](https://agentskills.io/specification) 且允许导入自定义技能的助手里，使用它的技能导入入口。支持 ZIP 时选上传用 ZIP；只收目录时先解压，选含 `SKILL.md` 和 `scripts/` 的那一级。只允许粘贴提示词时，也可以用 [SKILL.md](SKILL.md) 做手算预演，但不等同于真实导入。
2. 新建会话，选中技能，复制下方这句话。如果宿主没有脚本环境，技能可以按文档手算；若明确需要跑代码，使用下面的本地命令。

> 用人民币算三人旅行账。A 垫房费 300 元，A、B、C 三人均分；B 垫打车 60 元，只由 B 和 C 平分；C 已还 A 30 元。三人同意相互抵扣。请列出本轮待付金额和总消费。

**预期：** 总消费 **360 元**，**B 待付 A 70 元，C 待付 A 100 元**。C 已还的 30 元不能重复计入消费。再试「A 垫了 100 元，其中一人没参加」，应先问清分摊人及币种。

仅人民币逐笔均分；2–26 个匿名代号。不同币种、退款未结、重复或还款对不上时先确认，不用姓名、票据截图或账户。

## 在小红书预览（不提交审核）

1. 打开[小红书创服 · RED Skill](https://creator.xiaohongshu.com/new/skill-hub)，新建或进入对应技能，按[填写单](listing/PUBLISH.md)核对英文标识 `trip-split`、显示名称、描述、版本和场景标签。
2. 按页面提示选内层技能 ZIP；如果只允许目录，选解压后含 `SKILL.md` 的那一级。若登录后有预览或测试入口，用上述句子实际验收；若页面没有该入口，先在能导入自定义技能的助手内验证，再决定是否提审。未核实创服中每个账号的入口样式。
3. 核对结果、边界输入和无脚本时的反馈，再自行决定是否提交。技能不使用小工具的 H5 模拟器。

## 在本地复测（从仓库下载或克隆后的根目录运行）

只需 Python 3.9+，不用网络、外部包或密钥。Windows 可将 `python3` 换为 `py -3`。

```sh
cd skill/trip-split
python3 verify.py
```

验证脚本从仓库源文件重建本目录的技能 ZIP，然后在临时目录解压运行。若只下载了技能 ZIP，可解压并在含 `SKILL.md` 的目录复制下面示例；匹配预期值就能核对算术，无需宿主模型。

```sh
python3 -I scripts/split.py <<'JSON'
{"currency":"CNY","people":["A","B","C"],"expenses":[{"id":"hotel","paid_by":"A","amount":"300.00","split":["A","B","C"]},{"id":"cab","paid_by":"B","amount":"60","split":["B","C"]}],"repaid":[{"id":"r1","from":"C","to":"A","amount":"30"}]}
JSON
```

PowerShell 可将 JSON 放在不带 BOM 的 UTF-8 文件 `sample.json`，运行 `cmd /c "py -3 -I scripts/split.py < sample.json"`。选择文件时不要带入私人账单、凭证或其他无关信息。

## 已测和待测

原开发测试：55 组命令行用例，600 份固定种子匿名账本验证逐笔守恒、零头、个人净额和结算。Agent Skills 格式检查、`redskillhub-upload` 1.0.6 本地 `prepareBundle` 解包和重打包比对通过。 原内包 SHA-256：`07598f2e18c85fa316faaff0cca9755a5afbe015e03d7cd3bb649c9a8db09e43`。

尚未在登录后的 RED Skill 创服或实际用户助手中验收自然语言调用，没有代提审或上架。本次只补说明，上传 ZIP 与上架资料 ZIP 未改动。
