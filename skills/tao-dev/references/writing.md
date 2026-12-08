# 写作与内容取舍 / Writing and editing

回复用用户指定的语言，未指定就沿用交流语言。文档按读者和自身的 `locale` 编写，中英文都可以直接写。命令、路径、代码标识、协议字段和直接引语保持原样。

同一概念用同一名称。业务用词查当前项目的术语表；tao 的概念查本技能的[术语表](glossary.md)。先说结果或待决定的问题；写步骤时，先说适用条件，再写动作。改写不改变事实：保留范围、条件、结果和未知之处，不替原文补上没有依据的细节。

## 中文写法

把“进行……的确认”等绕口的说法改成具体动作：

| 不这样写 | 改成 |
|---|---|
| 对导出测试进行执行，并对测试报告进行保存。 | 运行导出测试，保存测试报告。 |
| 部署完成后进行上一版的恢复操作，前提是线上探针失败。 | 部署完成后，如果线上探针失败，就恢复到上一版。 |
| 并发导入测试前两次失败，第三次才过。跨进程写入还没测。 | 并发导入测试前两次失败，第三次通过；未测跨进程写入。 |

## English style

Use the active voice when the source names the actor. Keep distinctions such as *not run* versus *failed*.

| Avoid | Prefer |
|---|---|
| A check of the configuration defaults is performed by the importer. | The importer checks the configuration defaults. |
| A retry is permitted, but not required, after a timeout. | After a timeout, a retry is optional. |
| The targeted tests were run successfully. No run of the full regression suite was performed. | The targeted tests passed. The full regression suite was not run. |

## 内容取舍 / What to keep

长期文档保留当前行为、可核对的承诺、仍有效的决定及其理由，以及操作所需的信息。旧行为仍影响兼容、迁移或操作时才保留。本次改动的范围、结果和验证摘要写进计划；命令日志、试验记录和落选原型放临时目录或 CI 产物。需要保留可复核的依据时，见[结果保存](planning.md#结果保存)。
