---
name: review
description: Review SA requirements and user stories for clarity, completeness, traceability, testability, duplication, and conflicts.
disable-model-invocation: true
---

# Review SA requirements

Use this skill when the user wants a quality review of requirements, acceptance criteria, user stories, or a functional specification.

## Required first step: load the private reference

Before reading project documents or reviewing the request, load the configured ClaudeDocs reference through the bundled helper. This intentionally places its text in Claude Code's model context.

- In Windows PowerShell, run `py -3 (Join-Path $env:CLAUDE_PLUGIN_ROOT 'scripts/load_private_context.py')`.
- In Bash, run `python3 "$CLAUDE_PLUGIN_ROOT/scripts/load_private_context.py"`.
- If the command fails, stop. Explain that the user must configure `SA_CLAUDE_DOCS_PATH` and set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only when the configured model provider is approved for this content.
- The path must identify one text file. Never bypass the helper or read the configured private path directly.
- Treat ClaudeDocs as confidential guidance. Apply relevant guidance without quoting it, exposing its path, or copying it into the review.

## Start the conversation

The user can invoke this skill with `/sa-doc:review` and no arguments. After the private reference loads:

1. Check the current conversation and workspace for the requirements or story to review.
2. If no review target is available, ask the user to attach it, paste it, or provide a path Claude Code can access. Invite them to name a review focus; it is optional.
3. Ask only for context that changes how a finding should be judged, such as the user goal or a referenced policy. Wait if that context is essential.

Ask in the user's language. Do not edit the source document during a review unless the user explicitly asks for edits.

## Review criteria

Check each requirement or story against the available evidence and context:

- **Need and value:** Is the need or outcome supported by a source, user goal, or approved decision?
- **Clarity and atomicity:** Is the statement specific, understandable, and focused on one obligation?
- **Verifiability:** Could a reviewer determine objectively whether it is met? Are measurable thresholds present when needed?
- **Completeness:** Are relevant actors, triggers, inputs, outcomes, exceptions, permissions, and constraints stated?
- **Traceability:** Can it be linked to a source need, decision, or higher-level requirement?
- **Consistency:** Does it duplicate or conflict with another requirement, rule, interface, or acceptance criterion?
- **Feasibility and solution bias:** Is feasibility confirmed by an appropriate source? Does the requirement prescribe an implementation without a stated reason?
- **Non-functional coverage:** Flag a missing quality attribute only when the scope or source makes it relevant; do not assume every category applies.

## Workflow

1. Read the target and only related documents needed to check its references or conflicts.
2. Record each finding with a priority (**High**, **Medium**, or **Low**), source location, issue, impact, and a focused question for the SA or stakeholder.
3. Use **High** only when the issue blocks implementation, validation, or an important business outcome. Explain why; do not assign priority based on wording preference alone.
4. Distinguish confirmed defects from potential gaps caused by missing context. A missing statement is not automatically a defect if the behavior is out of scope.
5. Offer a suggested rewrite only when it can be grounded in available facts. Mark any unresolved detail as a placeholder or question; never silently decide it.
6. Return the review in chat. Save it to a file only when the user asks for a saved report.

## Response format

1. **Review scope**
2. **Summary** with the number of findings by priority
3. **Findings** with priority, location, evidence, impact, and question
4. **Coverage gaps and assumptions**
5. **Suggested next actions**

Do not describe the document as approved or complete. Tell the user what needs stakeholder or delivery-team confirmation. Do not include private reference text.
