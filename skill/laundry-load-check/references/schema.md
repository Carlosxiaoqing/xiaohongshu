# 参数与结果（UTF-8 JSON）

顶层必须有 `items` 数组（1–100 项），可选 `programs`（0–20 项）；不接收文件路径或超出 32 KiB 的输入。代称限 1–40 个字，使用无个人信息的中性短名称，重复检查时不区分大小写和全角/半角形式。JSON 拒绝重复字段、额外字段和 `NaN`。

| 衣物字段 | 内容 |
|---|---|
| `name` | 必填简短代称，如「白棉衫」，不要填身份信息 |
| `care` | `machine` 允许机洗；`hand_only` 只可手洗；`professional_only` 标签要求专业处理；`no_home_wash` 不可家庭洗涤；未知填 `null` 或省略 |
| `max_c` | 抄标签标出的最高摄氏温度（1–95，整数）；未知填 `null`，不按商品名猜测 |
| `motion` | 标签允许的最强档：`normal` 标准，`mild` 轻柔，`very_mild` 非常轻柔。ISO 类洗标下横线仅为人工核对线索，不从图猜档 |
| `color` | 人工分组 `white` 白、`light` 浅、`dark` 深、`bright` 鲜艳 |
| `fabric` | 人工分组 `regular` 常规、`delicate` 易损、`heavy` 厚重、`lint` 明显易掉毛；不是自动辨识衣料 |
| `dye` | `stable` 用户确认无已知掉色风险；`new_or_bleeds` 新彩衣或有掉色风险；未知填 `null` |
| `restriction` | `none` 已确认无其他限制；`alone` 明示需单独清洗；`review` 另有待核对限制，如特定程序、翻面或需网袋 |
| `soiling` | `normal` 常规；`heavy_or_special` 重污或特殊污染，暂不进入洗涤候选 |

机洗项 7 个条件缺任意一项会待补，`restriction=none`、`dye=stable` 不可默填。非机洗项只需抄 `care`，不会放入机洗候选；如果给了明显冲突的机洗强度，就拒绝并请核对。衣料组只是预分类，不能说明同组衣料一定相容。

程序只填已知条件，如 `{"name":"轻柔30","temp_c":30,"motion":"mild"}`。不换算英制标签、冷水或点数，不按厂家的档名猜强度。省略 `programs` 只给共同上限；明确传空数组表示没有可核对程序。不能确认的程序请先不录、明确告知用户未核对。

输出 `candidate_batches`（按色组和衣料分组，温度上限取最小、强度上限取最轻），`separate_candidates`（每件各列，绝不把有染色风险的几件并组），`not_machine`（保持标签状态），`hold`（逐件列原因）。`within_limits` 只说明该程序不超过已输入的两项上限，不表示洗净、保护衣料或满足机身容量。`none_within_limits` 不应改用更热或更强的档位。对易损饰件、指定档位的材质、婴儿护理、消毒、发霉或特殊污染，不以本结果为洗涤指令。

解释洗标语义参考 [GINETEX](https://www.ginetex.net/article/care-symbols)，按颜色、织物和新衣分篮的场景参考 [Whirlpool](https://www.whirlpool.com/blog/washers-and-dryers/how-to-sort-separate-laundry.html)。不复制护理图形，不用通用分组覆盖衣物说明。
