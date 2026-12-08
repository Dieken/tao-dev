---
schema: tao.project.spec/v0.1
id: "{{DOC_ID}}"
title: "{{TITLE}}"
locale: "{{LOCALE}}"
status: draft
---

# {{TITLE}}

<!-- tao:section scope -->
## {{heading.scope}}

{{SCOPE}}

<!-- tao:section requirements -->
## {{heading.requirements}}

```{req} {{REQ_TITLE}}
:id: {{REQ_ID}}
:status: proposed

{{REQ_BODY}}

<!-- tao:field acceptance -->
**{{label.acceptance}}:** {{REQ_ACCEPTANCE}}

<!-- tao:field source -->
**{{label.source}}:** {{REQ_SOURCE}}
```
