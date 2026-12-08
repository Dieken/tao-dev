# 工具入口

下文的 `tao` 指用 Python 运行当前技能目录里的 `scripts/tao.py`，不调用全局同名程序。仓库内的入口是 `skills/tao-dev/scripts/tao.py`。用 `--project <root>` 指定项目。技能的资源 URI 没有本地执行入口时，只能阅读说明。安装依赖和查找技能路径见 [运行环境](runtime.md)。

| 命令 | 用途 |
|---|---|
| `tao doctor` | 检查哪些功能可用，不写文件 |
| `tao show <ID>` | 查找 ID 的定义位置 |
| `tao id new <TYPE> --count <N>` | 批量生成唯一 ID；JSON 使用 `outputs.ids` |
| `tao new --slug <slug> [--locale en\|zh-Hans]` | 只创建计划初稿，不创建规格或设计 |
| `tao status [CHG\|DOC\|计划相对路径]` | 查看任务数、待办和源文件位置；不指定目标时列出所有计划及相关文档 |
| `tao verify [--baseline <项目相对 JSON>] [--check-terms]` | 校验纳入管理的文档；可检查术语和未经退役就删除的历史 ID，不运行项目测试，也不验收交付 |
| `tao docs build` | 从配置的书籍入口构建本地 HTML |
| `tao project inspect` | 查看文档配置、项目路径和配置摘要，不写文件 |
| `tao project configure --from <TOML> [--expect <digest>]` | 按指定文件更新项目配置 |
| `tao retire <ID> --reason <说明> [--apply]` | 预览退役操作；加 `--apply` 才会执行 |

## 查询与进度

需要让程序读取结果时，用 `--format json`。

如果无关草稿有错，`status` 和 `show` 仍返回查到的结果，但标为 `partial`、`outputs.documents_valid=false`。要完整校验请用 `verify`。如果要查的任务清单缺失、关联错误或结构损坏，进度为 `unavailable`，计数为 `null`。`tasks_complete` 只表示任务全部勾选，不能证明已验证、已审查或已交付；请查看 [计划原文](planning.md#结果保存)。

`status` 只列计数、待办和源文件位置，不复制已完成任务或验证正文，也不运行检查。`new` 和 `status` 不决定下一步做什么，生成计划不等于批准执行。分配新 ID 时会跳过草稿和退役记录里的已有 ID，不需要先校验整本书。

要找定义，用 `show`；需要完整的文档索引时，用 `python <skill>/scripts/validate_documents.py --project <root> --format json <文档相对路径...>`。

## 文档校验

`tao verify` 校验纳入管理的文档。它检查元数据、必需章节和字段、ID、引用关系，以及导航是否能到达每页、有无循环。输出包含文档是否有效、数量、是否检查过删除，以及发现的问题。它不运行项目测试、代码检查或构建，也不能证明内容正确、来源可靠、实现完成或交付通过。内容怎么核对见 [语义审查](review.md)，结果怎么记见 [持久计划](planning.md#结果保存)。

要把诊断交给静态分析工具，用 `tao verify --format sarif`。输出采用 SARIF 2.1.0，保留规则号、严重度、问题位置、相关位置和修正建议；文档数量和删除检查状态放在 run properties 中。其他命令不支持 SARIF。

加 `--check-terms` 可按源文档的 `locale` 查用词，不按诊断文字的语言选词表。仅当同语言词表里明确列出了这一不建议使用的词、只有一个首选写法且不限定使用范围时，才报 `TAO-TERM-001`。提示会指明正文位置和相关词条，不改写、不影响文档有效性或退出状态。检查跳过引用、代码和术语定义，不猜测词义，也不推算 Git 改动范围。项目可以按自己的改动筛选提示。`terminology_checked: true` 只表示跑过检查，不表示一定有词表或文风合格。不开启时，输出不变。

需要防止正式 ID 未经退役直接消失时，由调用方从明确的历史版本生成基线，并传入项目内 JSON 文件：

```json
{
  "schema_version": "1",
  "source_revision": "目标版本或提交",
  "ids": ["DOC_...", "REQ_..."]
}
```

文件只允许这三个字段；`ids` 必须是无重复的合法 ID 数组。提供基线后，缺失且没有退役记录的 ID 报 `TAO-ID-003`，输出同时记录基线路径、来源版本和 ID 数量。未提供基线时 `deletion_checked` 保持 `false`；tao 不猜测 Git 分支、远端或出版目录。基线生成和历史版本检出由项目 CI 管理。

## 可选项目配置

项目配置不是 `status`、ID 分配或计划骨架生成的前置条件；这些操作不创建配置或扫描其他项目。

1. `tao project inspect` 只读文档配置、项目路径和 `config_digest`。
2. 核对纳入管理的文档范围、书籍入口页面、语言及项目内输出路径，在项目临时目录写 TOML 草稿，保留无关配置。
3. 用 `tao project configure --from <项目相对草稿>` 写入；已有配置使用 `inspect` 返回的 `config_digest` 配合 `--expect` 检测冲突。
4. 忽略临时产物，用 `tao verify` 校验受管理文档；需要出版时另行调用 `tao docs build`。

`.tao/config.toml` 只管理文档、语言、出版和项目内路径，不接受 `verification` 配置表。测试、静态分析、类型检查、构建的命令、超时、缓存和报告由项目的 `justfile`、`Makefile`、`package.json` 或 CI 管理。tao 不查找、运行或缓存这些检查，也不安装业务依赖。

怎么选工程工具、安排检查、验证检查能否拦住不合格的改动，见 [工程质量与资源预算](engineering-quality.md)。这些检查仍由项目运行，不交给 `tao verify`。
