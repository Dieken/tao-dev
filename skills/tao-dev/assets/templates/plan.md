---
schema: tao.project.plan/v0.1
id: "{{DOC_ID}}"
title: "{{TITLE}}"
locale: "{{LOCALE}}"
status: draft
# Link existing spec_docs/design_docs only when relevant; neither is a prerequisite.
# Use inline tasks by default, or tasks_doc for one attachment with the same change.
change: "{{CHG_ID}}"
---

# {{TITLE}}

<!-- tao:section scope -->
## {{heading.scope}}

<!-- State what is in and out of scope when the boundary affects acceptance. -->
{{SCOPE}}

<!-- tao:section references -->
## {{heading.references}}

{{REFERENCES}}

<!-- tao:section design -->
## {{heading.design}}

{{DESIGN_REFERENCE}}

<!-- tao:section tasks -->
## {{heading.tasks}}

<!-- Describe verifiable results. Add dependencies only when they actually block work. -->
- [ ] `{{TASK_ID}}` {{TASK_TITLE}}
  - verify: {{TASK_VERIFY}}

<!-- tao:section verification -->
## {{heading.verification}}

{{VERIFICATION}}

<!-- tao:section questions -->
## {{heading.questions}}

{{QUESTIONS}}
