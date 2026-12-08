# 写作与内容取舍 / Writing and editing

回复用用户指定的语言，没指定就沿用交流语言。文档用读者需要的语言，并与自己的 `locale` 一致。中英文都可以直接写，不必先写一种再翻译。命令、文件名、符号、协议字段和引用保持原样。

Write in the user's chosen language, or continue in the language of the conversation. For documents, follow the intended audience and the document's `locale`. Write English and Chinese directly. Keep commands, paths, code symbols, protocol fields, and quotations intact.

## 中文写法

用读者熟悉的词，同一概念用同一个名称。先说结果、依据或还要决定什么。写操作步骤时，先说明条件，一步只写一个动作。遇到词义不清时，查[项目术语表](glossary.md)。

| 不这样写 | 改成 |
|---|---|
| 对该路径实施验证并产出制品 | 运行导出测试，保留报告。写清动作和结果。 |
| 给每份文档分配一个身份 | 给每份文档分配一个标识符。区分 ID 和认证身份。 |
| 进行配置项默认值有效性确认 | 检查配置的默认值。用动词，不堆名词。 |
| 构建部署后进行回退操作，若线上探针失败 | 如果线上探针失败，回退到上一版。把条件放在动作前。 |
| 已完成全方位验证 | 定向测试通过；未运行全量回归。说清覆盖范围。 |
| 先跑测试失败，再改两次，第三次过了 | 保留仍有用的结论，例如“并发用例通过；未验证跨进程写入”。不记重试经过。 |

## English style

Use words your readers use. Name each concept consistently; check the [project glossary](glossary.md) before introducing a synonym. Put the result or decision first. In procedures, put the condition before the action and give one action per step. Do not restrict English to a fixed vocabulary or forbid standard technical terms.

| Avoid | Prefer |
|---|---|
| Execute the verification procedure and produce the resulting artifact. | Run the export test and save its report. Name the action and output. |
| Give every document an identity. | Give each document an identifier. Keep identifiers distinct from authenticated identities. |
| Perform configuration default validity confirmation. | Check the configuration defaults. Use a verb instead of a stack of nouns. |
| Roll back the release in the event that the probe fails. | If the probe fails, roll back to the previous release. Put the condition first. |
| We performed comprehensive validation. | The targeted tests passed. The full regression suite was not run. State what you checked. |
| We edited the importer twice, then the third test run passed. | The concurrent import test passed. Cross-process writes were not tested. Keep the result and its limit, not the sequence of attempts. |

## 内容取舍 / What to keep

长期留在文档里的段落，要能帮助读者了解当前行为、核对承诺、理解仍有效的决定，或安全完成操作。否则就删掉或移到别处：计划写本次的范围、交付结果和验证摘要；命令日志、试验过程、失败记录和落选原型放临时目录或 CI 产物。旧版本行为只有在仍影响兼容、迁移或操作时才留。按[持久计划](planning.md#结果保存)保存能复核的依据，不记会话流水账。

Keep a paragraph in long-lived docs if it explains current behavior, lets a reader check a commitment, explains a decision still in force, or supports safe operation. Otherwise cut or move it. Keep the scope, delivered results, and current verification summary in the plan. Put raw logs, traces, and discarded prototypes in scratch space or CI artifacts. Preserve old behavior only when it still matters for compatibility, migration, or operation. See [saving results](planning.md#结果保存).
