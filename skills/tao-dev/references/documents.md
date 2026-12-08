# 文档管理入口

先找已有文档：知道 ID 时用 `tao show <ID>` 定位。小改动直接更新原文档，保留 ID，核对受影响的引用、任务和导航。只有需要单独维护一份内容时才新建文档。

## 文档归属

| 内容 | 默认位置 |
|---|---|
| 单项功能的承诺和验收条件 | 规格（`spec`）：`docs/product/<capability>.md` |
| 系统或模块的边界、接口和取舍 | 设计（`design`）：`docs/engineering/<module>.md` |
| 多次改动会沿用的重要决定 | 决策（`decision`）：`docs/engineering/decisions/<slug>.md` |
| 本次变更的范围、任务和验证结果 | 计划（`plan`）：`docs/plans/<yyyy-mm>/<yyyymmdd>-<slug>.md`；需要单独维护任务时，用一份[任务附件](planning.md)（`tasks`） |
| 用户操作、运维步骤、项目术语 | 指南（`user-guide`）、运维手册（`runbook`）、术语表（`glossary`）：`docs/user/`、`docs/operations/`、`docs/glossary.md` |
| 文档书籍的阅读顺序 | 导航（`navigation`）：在已有 `toctree` 中加入新页面，不必照搬磁盘目录，见[出版](publication.md) |

目录可按项目调整。计划引用规格和设计，不复制长期承诺或理由。审查详情和原始日志放在 `temporary`（默认 `tmp/tao`）或 CI 产物中，不分配正式 ID，也不收入书中。README、技能指令和临时 Markdown 不自动纳入管理。

## 使用模板

运行 `python <skill>/scripts/read_profile.py plan --locale zh-Hans` 查看中文计划的结构和模板；把 `plan` 和 `zh-Hans` 换成所需类型和语言。必需章节、字段及允许的关系以[注册表](../assets/document-profiles.json)为准。

模板只给出最小结构。按内容增减可选章节：需要写验收场景时，在规格的 `cases` 章节加入 [UC 片段](../assets/templates/uc-block.md)；有实际验证结果时，在计划中添加 `verification`，见[结果保存](planning.md#结果保存)。先删去无用的可选章节，再填完保留的 `{{变量}}`。可翻译标题和显示标签，不翻译 `tao:section` 和 `tao:field` 标记中的键。条目示例见[正文写法](document-content.md)。

## 标识与关系

新对象用 `tao id new` 分配 ID，例如 `tao id new REQ --count 3`。移动、改标题或[翻译](localization.md)时保留原 ID；复制为新对象时分配新 ID。文件名中的日期或短名称不是 ID。

设计用 `spec_docs` 引用规格，计划可用 `spec_docs` 和 `design_docs` 引用依据。长期设计不绑定某次变更；计划的 `change` 定义 CHG，任务附件引用同一 CHG。正文用 `{need}` 引用对象，用相对链接指向项目文档；反向关系由工具生成。

## 检查与保存

用[文档校验](tools.md#文档校验)检查结构和引用，用[语义审查](review.md)核对内容和依据。校验通过不等于需求已接受或实现已交付。文档不再适用时，按[退役规程](retirement.md)处理引用和导航。
