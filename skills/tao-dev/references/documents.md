# 文档管理入口

先找到项目根目录，弄清要查什么、哪个文档是依据，再决定是查找、编写、更新、审查、校验、出版还是退役。按需要查看 [正文写法](document-content.md)、[出版](publication.md)、[本地化](localization.md) 和 [退役](retirement.md)。跟踪进度见 [持久计划](planning.md)。结构以技能包里的 [注册表](../assets/document-profiles.json) 和模板为准，不另订一套。

## 选择与范围

tao 管理九类文档：规格（`spec`）、设计（`design`）、计划（`plan`）、任务（`tasks`）、决策（`decision`）、用户指南（`user-guide`）、运维手册（`runbook`）、术语表（`glossary`）和导航（`navigation`）。按内容选文档，不必依次写规格、设计和计划。小改动直接更新作为依据的原文档。README、技能指令和临时 Markdown 不会自动纳入管理。审查详情和原始证据不另设正式格式、不分配 ID，也不收入文档书籍。

用 `python <skill>/scripts/read_profile.py plan --locale zh-Hans` 查看所需的格式和语言，例子查看的是中文计划。用模板创建文档后，填完所有模板变量，不把提示语留作项目结论。

先查已有定义、引用和相关材料。知道 ID 时可用 `tao show <ID>` 定位。修改原对象时保留 ID，同时更新受影响的契约、任务、链接和导航。改变需求、决定或验收标准时要有依据。

## 文档归属

| 内容 | 默认位置 |
|---|---|
| 用户能理解并说出名称的功能、REQ 或 UC | `docs/product/<capability>.md` |
| 系统或模块的边界、接口、失败处理和取舍 | `docs/engineering/<module>.md` |
| 不止一次改动会用到的长期技术决定（ADR） | `docs/engineering/decisions/<slug>.md` |
| 一次变更的计划与任务、当前验证摘要 | `docs/plans/<yyyy-mm>/<yyyymmdd>-<slug>.md` |
| 用户操作、运维、术语 | `docs/user/`、`docs/operations/`、`docs/glossary.md` |
| 审查详情、执行日志、临时摘要 | `temporary`（默认 `tmp/tao`）或 CI 产物，不纳入文档书籍 |

项目可调整上述目录。规格写系统承诺，设计写实现依据，计划引用它们，只写这次做什么、不抄原文。重要决定要在多次工作中沿用时，才单独写 ADR。`.tao/` 只放项目配置和工具需要的本地数据，不记录开发阶段。

日期和文件名里的短名称（slug）方便查找，不是对象 ID。新文档加到已有 `toctree`，不按磁盘目录再建一份导航。长期文档保留当前行为、理由、限制和仍有用的依据。计划完成后该把哪些内容留在哪，见 [持久计划](planning.md#完成后的知识归属)；临时材料和结论见 [结果保存](planning.md#结果保存)。

## 元数据与结构

文档保留 YAML 前置元数据、受支持的 `schema`、唯一 DOC、标题、`locale` 及对应文档格式的基础字段。正文使用自然语言和已有 `<!-- tao:section key -->`、`<!-- tao:field key -->` 稳定键。章节按实际内容组织，不强制固定顺序、数量或无关章节；重复键非法。保留各类型的必要语义章节：`spec` 的 `scope`／`requirements`、`design` 的 `overview`／`architecture`、`plan` 的 `scope`（内联任务所在章节使用 `tasks` 键）、`tasks` 的 `tasks`、`decision` 的 `decisions`、指南与运维手册的 `steps`、术语表的 `terms`、导航的 `contents`。

基础必填字段为 `schema`、`id`、`title`、`locale`、`status`。不维护 `created`／`updated`：编辑时间不能说明知识仍有效或任务已有进展；确有业务意义的生效日期、观察时间写入相应正文。退役记录使用 `retired_on` 标识具体事件。检查的输入、执行时间与限制按 [结果保存](planning.md#结果保存) 记录，不另设正式证据元数据。

条目用 MyST `req`、`uc`、`adr` 块。任务用不嵌套的复选框，写 TASK ID 和 `verify`；`relates`、`depends_on`、`evidence` 按需要填写，见 [持久计划](planning.md)。`accepted` 等状态要如实记录决定，不能因为格式校验通过就自动设置。

## 标识与关系

ID 为 `TYPE_YYYYMMDD_16位随机串`，采用现有安全随机分配器；类型为 DOC、REQ、UC、ADR、TASK、CHG。`tao id new REQ --count 3` 批量返回，不写编号台账。移动、标题变化和翻译保留 ID；复制新对象分配新 ID。

计划的 `change` 定义 CHG；任务文档的 `change` 引用计划 CHG。设计以 `spec_docs` 引用规格，计划以 `spec_docs`／`design_docs` 引用依据，`tasks_doc` 可选且唯一。设计不声明 `change`，长期方案不归属于一次实施；多个计划可以引用同一设计。正文引用使用 `{need}` 和项目内相对链接；关系仅维护正向字段，反向索引由工具生成。计划前的规格与设计不需注册 CHG。

## 检查与保存

用 [文档校验](tools.md#文档校验) 检查源文档结构和引用关系，用 [语义审查](review.md) 判断内容。格式合格不等于内容正确、实现已经完成或交付已经验收。

退役正式文档前，更新引用和导航，留下查找原记录所需的信息，不删除无关材料。
