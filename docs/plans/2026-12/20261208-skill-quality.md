---
schema: tao.project.plan/v0.1
id: DOC_20261208_18SV5AK8YKVD8KFB
title: tao-dev 写作、方案与工程质量规程
locale: zh-Hans
status: draft
change: CHG_20261208_SHTZC8N91T44QKAA
---

# tao-dev 写作、方案与工程质量规程

<!-- tao:section scope -->
## 目标与边界

改进分发技能的双语写作、长期内容取舍、产品与技术选型、交付切分和质量验收。重要选型比较三个可行方案，先选产品方向；局部修改不增加估时或持久计划负担。使用方项目拥有工程工具、预算和 CI；不新增文档格式，不编排开发或安装工程工具。真实模型试验须另行授权。

<!-- tao:section tasks -->
## 任务

- [x] `TASK_20261208_HKSSE7G3ZZXNEAPE` 提供双语写作、产品比较和轻量计划规程
  - verify: 检查技能链接和双语模板，人工核对正文取舍、三种产品候选及局部修复不估时的边界
- [x] `TASK_20261208_2Z6GEXJQ8MZ7HP52` 提供技术比较、复杂度、资源预算和验证效率规程
  - verify: 在隔离示例验证静态复杂度和可计数的资源上限，区分合规、违规与检查故障
- [x] `TASK_20261208_51VX74GWGQQKPS2F` 提供可选的双语术语诊断
  - verify: 用中英文受管理文档检查正文、引用、代码、作用域和可选输出，默认校验不变
- [ ] `TASK_20261208_V7ZRFPWYV8V6HKZD` 提供可复用的技能行为评测案例
  - verify: 校验六个案例的初始状态、产物和判定依据；客户端及真实模型结果另报

<!-- tao:section verification -->
## 验证

写作、产品比较和轻量计划规程静态核对；以本计划及导航为输入运行 `just docs-verify`，以 `tests/test_read_profile.py` 和 `tests/test_packaging.py` 核对模板读取和技能分发。没有运行客户端或模型会话。

工程质量示例使用隔离目录：分别用 Ruff `C901` 和 Python 读取预算检查核对合规、违规和工具无法执行三条路径。

术语检查用隔离项目覆盖中英文、误报反例、作用域与冲突、默认校验、JSON 与 SARIF；未评估实际项目的文风或误报率。
