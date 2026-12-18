# 换线够不够 · v1.0.0

图解说用 720 米，新线标签写 125 码一团，手上还有一些余线。这个 RED Skill 先对线长与小样口径，再分色算整团数：只扣确认能混用的余线，批次未知的单列。没有小样、密度不同或只给克重时，不把算术当成确定的采购清单，也不会代下单。

场景参考[编织换线和染批的公开讨论](https://post.smzdm.com/p/al383dno/)。线标和小样按 [Craft Yarn Council](https://www.craftyarncouncil.com/node/82) 核对，1 码 = 0.9144 米按 [NIST 长度单位换算](https://www.nist.gov/system/files/documents/2025/12/23/2026_NIST_HB133_AppendixE-20251222.pdf#page=22)。

## 下载哪个 ZIP？

- [导入或上传：yarn-switch-check.zip](yarn-switch-check.zip)。这是 RED Skill，不是浏览器小工具。
- [上架资料包（先解压）：yarn-switch-check-listing.zip](yarn-switch-check-listing.zip)。含原上传 ZIP、[填写单](listing/PUBLISH.md)、[图标](listing/icon.png)与[封面](listing/cover.jpg)。只上传取出的内包。

## 先试用：导入后复制这句话

在支持 [Agent Skills](https://agentskills.io/specification) 自定义导入的助手中选择内包；如果只收目录，就解压选择含 `SKILL.md` 和 `scripts/` 的那一级。在新对话选中「换线够不够」，输入：

> 图解主色要 720 米，新线一团 125 码；主色有可混用的同款同色同批余线 120 米，另有 80 米批次不明。包边要 95 米，新线一团 80 米，有可混用余线 30 米。两色我都要多留 10%。这两色用同系列线和同一针法，按图解条件测得每 10 cm 20 针 28 行，与目标一样。请分色算还需多少团，并写出哪些余线没扣。

**预期：**每团 125 码即 114.3 米；主色计入余量后为 792 米，扣 120 米后差 672 米、向上进位 **6 团**，多 13.8 米；包边还差 74.5 米，对应 **1 团**。80 米批次未确认，不抵扣。

再试「毛衣从 100 克旧线换成 100 克新线，要几团？」应先问图解和新线标签的线长，不直接换算克数。将小样改为 22 针 28 行时，仍可以核对数字，但结果应标为**条件换算**，不能保证按原图织出的尺寸。

## 在小红书创服预览（不提审）

进入[创服 RED Skill 管理](https://creator.xiaohongshu.com/new/skill-hub)，按[上架填写单](listing/PUBLISH.md)选择当前可用的手作/编织场景，填中文名称与英文 ID，选择技能内包。若后台提供预览，跑上面的米码、未知余线和小样差异三例；若没有预览入口，用支持自定义技能的助手先验证。创服当前字段、是否支持脚本和上线流程以实际界面为准。

## 本地复测

在仓库根目录下运行，只需 Python 3.9+，无需 API 密钥、网络或外部库。Windows 可将 `python3` 换成 `py -3`。

```sh
cd skill/yarn-switch-check
python3 verify.py
```

复测脚本会重建 ZIP，然后解压并用解包代码跑测试。也可直接下载内包解压，在同级目录运行下面这例：

```sh
python3 -I scripts/estimate.py <<'JSON'
{"basis":"pattern_length","swatch":{"unit":"per10cm","target_stitches":"20","target_rows":"28","actual_stitches":"20","actual_rows":"28"},"colors":[{"id":"main","need":{"value":"720","unit":"m"},"ball":{"value":"125","unit":"yd"},"extra_pct":"10","stash":[{"value":"120","unit":"m","match":"confirmed"},{"value":"80","unit":"m","match":"unknown"}]},{"id":"trim","need":{"value":"95","unit":"m"},"ball":{"value":"80","unit":"m"},"extra_pct":"10","stash":[{"value":"30","unit":"m","match":"confirmed"}]}]}
JSON
```

Windows PowerShell：把 JSON 存为不带 BOM 的 UTF-8 `sample.json`，再运行 `cmd /c "py -3 -I scripts/estimate.py < sample.json"`。

## 已测和待测

- 最终 ZIP 解包 **60 次命令行调用**：米码混用、精确进位、只差 0.01 米的进位边界、余线足够/未知/不同批、缺少小样、小样不同、8 色边界、错误单位、坏 JSON 及超大输入。另用独立有理数模型核对 **720 组项目、3,178 行分色结果**，验证进位最少且余额不会算错。
- 主样例在访问拦截下实跑：无网络、子进程、运行时外文件读写。未接入购物、支付、上传标签或账户功能。
- 通过 Agent Skills 格式检查及 `redskillhub-upload@1.0.6` [公开打包模块](https://unpkg.com/redskillhub-upload@1.0.6/cli/pack.mjs)的本地重打包逐文件比对。内包 5,381 字节，解压 10,014 字节，仅 `SKILL.md`、`scripts/estimate.py`，SHA-256：`6cb0590572786e48861a13225643b4dc5047ef60dc041569a136b52e00a391fe`。
- **未测**真实小红书账号导入、模型召回、创服部署及发布审核。RED Skill 无 H5 页面，不适用小工具模拟器和屏幕尺寸测试。当前没有上传、提审或发布。
