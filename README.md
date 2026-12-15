# 小红书小工具与 RED Skill

这是两个并列的交付目录。每项独立维护；请下载对应行的 ZIP，而不是仓库总包。GitHub 同步不等于小红书已上线。

**上架资料包先解压一层**，内含原上传 ZIP、填写清单 PUBLISH.md、图标与封面。小工具与 RED Skill 分开上传；资料包本身不是平台代码包。

| 类别 | 项目 | 功能 | 交付 |
|---|---|---|---|
| tool | [串珠配色室](tool/bead-studio/) | 逐颗配色、手围估算、用料和穿珠顺序 | [离线 H5 ZIP](tool/bead-studio/bead-studio-minitool.zip) · [上架资料包（先解压）](tool/bead-studio/bead-studio-listing.zip) · [填写单](tool/bead-studio/listing/PUBLISH.md) |
| tool | [退房再看一眼](tool/checkout-sweep/) | 六处查漏、出差与亲子及摄影三类场景可叠加 | [离线 H5 ZIP](tool/checkout-sweep/checkout-sweep-minitool.zip) · [上架资料包（先解压）](tool/checkout-sweep/checkout-sweep-listing.zip) · [填写单](tool/checkout-sweep/listing/PUBLISH.md) |
| tool | [一个字写三遍](tool/trace-recall/) | 描写、临写、默写三遍并排对照 | [离线 H5 ZIP](tool/trace-recall/trace-recall-minitool.zip) · [上架资料包（先解压）](tool/trace-recall/trace-recall-listing.zip) · [填写单](tool/trace-recall/listing/PUBLISH.md) |
| tool | gulu-monsters | 原仓库作品，保留原路径 | [原有 ZIP](tool/gulu-monsters/gulu-monsters-minitool.zip) |
| skill | [几点出门 · 行程倒推卡](skill/leave-on-time/) | 比较出发方案与到达风险 | [RED Skill ZIP](skill/leave-on-time/leave-on-time.zip) · [上架资料包（先解压）](skill/leave-on-time/leave-on-time-listing.zip) · [填写单](skill/leave-on-time/listing/PUBLISH.md) |
| skill | [这笔谁来分](skill/trip-split/) | 按每笔参与者均分，扣除已还款，核对到分 | [RED Skill ZIP](skill/trip-split/trip-split.zip) · [上架资料包（先解压）](skill/trip-split/trip-split-listing.zip) · [填写单](skill/trip-split/listing/PUBLISH.md) |

## 上传前

- **tool/**：[小工具官方开发指南](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/getting-started) · [打包验收](https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip) · [创服入口](https://creator.xiaohongshu.com/new/red-app)。ZIP 根目录单入口 index.html，离线运行，使用包内资源。请用同一个包做创服模拟器与两端真机测试。
- **skill/**：[SKILL.md 编写格式](https://agentskills.io/specification) · [RED Skill 发布工具](https://www.npmjs.com/package/redskillhub-upload/v/1.0.6) · [创服入口](https://creator.xiaohongshu.com/new/skill-hub)。ZIP 根目录 SKILL.md，按需附脚本；不与小工具离线包混传。

新项目的详情页含复测脚本说明、样例、预期结果和未经验证的事项。由创作者在平台预览、确认并自行提交，具体权限和限制以当次页面为准。
