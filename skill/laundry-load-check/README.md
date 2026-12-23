# 这几件能同洗吗｜RED Skill

面对一篮混在一起的衣服，把洗标和日常分篮信息抄下来，核对**一起洗的候选、单独考虑、不可机洗、待补资料**。可选用确认过水温和强度的几种洗衣机程序做对照；不用拍衣服、不需要账号、相册或连洗衣机。

## 两个 ZIP 怎么选

- [laundry-load-check.zip](laundry-load-check.zip)：RED Skill 上传包，ZIP 根目录就是 `SKILL.md`。不要传到小工具 H5 或 WorkBuddy 专家口。
- [上架资料包](laundry-load-check-listing.zip)：先解压一层，内含同一份代码包、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)和[封面](listing/cover.jpg)。图标和封面只是备用，不是 Skill 根目录依赖。

## 可复制的验收输入

> 白棉衫、白衬衣、深色外衣、新红衣的标签都允许机洗，分别是 40℃ 标准、30℃ 轻柔、40℃ 标准、30℃ 轻柔；都属常规衣料、普通污渍且无其它限制。前两件白色，第三件深色；新红衣是鲜艳的新衣，前三件已确认无掉色风险。围巾标仅手洗，皮饰外套标仅专业处理，旧布袋洗标看不清。已确认机器四档分别为 40℃ 标准、20℃ 标准、30℃ 轻柔、40℃ 非常轻柔。请分篮，并告诉我白色那篮有哪些档没超过上限。

应看到：**两件白衣同一候选，上限 30℃/轻柔；只有「轻柔 30」符合**。标准 20 虽不热但机械力度太强，很轻柔 40 虽较轻但太热。深色外衣另组，新红衣单独考虑，围巾和皮饰外套不进机洗，旧布袋待补资料。第二轮只把白衬衣的温度改成未知：这件应退出候选，不按 30℃ 或冷水猜测。两件会掉色的衣物也应分别列，而不是组成一篮。

输出是**候选，不保证可以直接开洗**。日常分组之外，还要核对标签其它限制、机型说明、容量和织物相容性。洗标温度是上限，不是目标温度；不能把“不可家庭洗涤”推断为“可干洗”。不提供消毒、烘干、特殊材质或被特殊物质污染时的洗涤建议；拿不准留待确认。

流程依据：[GINETEX 洗标解读](https://www.ginetex.net/article/care-symbols)、[Whirlpool 分篮指南](https://www.whirlpool.com/blog/washers-and-dryers/how-to-sort-separate-laundry.html)，分别支持洗标上限/强度与分色、织物和新衣的实际需求。不复制洗标图案，不以销量或下载排名作为选题证据。宿主本身可能处理用户主动输入的聊天内容；只需匿名衣物代称、已核实标签和程序，勿提交私人照片、地址或其他隐私。

## 在创服或本地测试

- **创服验收：**到 [RED Skill 创服](https://creator.xiaohongshu.com/new/skill-hub)选择内层 ZIP；若页面有不发布的预览，按上面两轮验收。没有预览则先离线复测，不要把提审当测试。后台实时字段、自然语言触发、平台是否允许运行所附 Python、真实账号私有预览、手机端均未验证；无法运行脚本的宿主应明说，不编结果。未登录、未上传、未提审或发布。
- **本地试用：**解压内层 ZIP，进入解压目录后执行。脚本只读取标准输入，经系统自带 Python 3.9+（标准库）运行。

      python3 scripts/check.py < examples/demo.json

  Windows PowerShell 用 `cmd /c "py -3 scripts\check.py < examples\demo.json"`（需已安装 Python launcher）；这是复测命令，不代表 Windows 实机已验证。结果结构见[样例输出](examples/expected.json)，数据格式见[参数说明](references/schema.md)。

- **回归：**从仓库根目录执行 `cd skill/laundry-load-check`，接着 `python3 verify.py`。脚本从交付 ZIP 解开其 5 个来源文件，在真实标准输入入口运行用例。覆盖温度/强度相互冲突、未知洗标、独立分篮、重复字段和代称、错误编码/字节限额、禁止主动读文件和联网、UTF-8 输出等。
- **重建（可选）：**`python3 bundle.py` 只构建代码 ZIP；`python3 make_art.py` 需要 Pillow 和 Noto CJK 字体，只重绘图标/封面；`python3 bundle.py --include-listing` 重建两份包。这些步骤不会上传内容。
- **包规范：**依据 [Agent Skills 结构](https://agentskills.io/specification)，用 [RED SkillHub 发布工具 1.0.6](https://www.npmjs.com/package/redskillhub-upload/v/1.0.6) 的本地打包助手复核，不调用登录或发布。适用代码 ZIP、发布表单和宿主能力以创服实际界面为准。
