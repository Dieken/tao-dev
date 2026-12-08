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

新建文档时，按文档类型和语言查看格式，例如 `python <skill>/scripts/read_profile.py runbook --locale zh-Hans`。输出中的 `template` 只是起点：`profile.sections` 列出该类型的章节，`profile.required_sections` 标出必需章节；元数据字段见 `base_metadata` 和 `profile.metadata`。有任务时，`tasks.fields` 和 `tasks.required_fields` 分别列出支持的字段和必填字段。不能运行脚本时，直接查[注册表](../assets/document-profiles.json)中对应的 `profiles` 条目和相关字段定义。只改措辞不必重查格式。

按已有事实选用可选项。例如，运维手册有已知的回滚条件和步骤，就写入 `recovery`；没有相关内容，不建空章节。填完保留的 `{{变量}}`。标题和显示标签可以翻译，`tao:section` 和 `tao:field` 标记中的键不翻译。条目示例见[正文写法](document-content.md)。

## 标识与关系

新对象用 `tao id new` 分配 ID，例如 `tao id new REQ --count 3`。移动、改标题或[翻译](localization.md)时保留原 ID；复制为新对象时分配新 ID。文件名中的日期或短名称不是 ID。

设计用 `spec_docs` 引用规格，计划可用 `spec_docs` 和 `design_docs` 引用依据。长期设计不绑定某次变更；计划的 `change` 定义 CHG，任务附件引用同一 CHG。正文用 `{need}` 引用对象，用相对链接指向项目文档；反向关系由工具生成。

## 检查与保存

用[文档校验](tools.md#文档校验)检查结构和引用，用[语义审查](review.md)核对内容和依据。校验通过不等于需求已接受或实现已交付。文档不再适用时，按[退役规程](retirement.md)处理引用和导航。
