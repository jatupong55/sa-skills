---
name: impact
description: Analyze a proposed requirement or scope change and trace its likely impact across SA documents, interfaces, data, and tests.
disable-model-invocation: true
---

# Analyze change impact

Use this skill before approving or implementing a change when the user needs to know which requirements, process steps, interfaces, data, or tests may be affected.

## Required first step: load the private reference

Before reading project documents or analyzing the request, load the configured ClaudeDocs reference through the bundled helper. This intentionally places its text in Claude Code's model context.

- In Windows PowerShell, run `py -3 (Join-Path $env:CLAUDE_PLUGIN_ROOT 'scripts/load_private_context.py')`.
- In Bash, run `python3 "$CLAUDE_PLUGIN_ROOT/scripts/load_private_context.py"`.
- If the command fails, stop. Explain that the user must configure `SA_CLAUDE_DOCS_PATH` and set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only when the configured model provider is approved for this content.
- The path must identify one text file. Never bypass the helper or read the configured private path directly.
- Treat ClaudeDocs as confidential guidance. Apply relevant guidance without quoting it, exposing its path, or copying it into the impact report.

## Start the conversation

The user can invoke this skill with `/sa-doc:impact` and no arguments. After the private reference loads:

1. Check the conversation and workspace for the change request and current project documents.
2. If the change is missing, ask what is changing and what business outcome is intended.
3. If relevant project documents are missing, ask which files or workspace area to inspect. Accept an attachment, pasted content, or an accessible path.
4. Ask which release, workflow, or system boundary is in scope only when it affects the impact assessment. Wait for the answer if required.

Ask in the user's language and do not ask for information already present in the conversation or sources.

## Workflow

1. Restate the requested change as a proposed change, not an approved decision.
2. Search the supplied project workspace for referenced requirement IDs, terms, interfaces, data entities, workflows, and related tests. Read only files relevant to the change.
3. Trace direct links first, then identify plausible downstream impacts. Label each **Direct**, **Potential**, or **Unverified** and cite the file and section or identifier that supports it.
4. Check at least the relevant areas among requirements, business rules, process steps, roles and permissions, API contracts, data, integrations, acceptance criteria, test plans, reports, and training material.
5. For each affected item, state what may need review or change and why. Do not claim the search is exhaustive when trace links are missing or some sources are unavailable.
6. Identify dependency, migration, compatibility, operational, and rollout risks only when supported by the project context. Put unknowns in **Questions and missing links**.
7. Do not modify project files during impact analysis. If the user later asks to apply changes, confirm the specific documents and edits before writing.

## Response format

1. **Change understood**
2. **Impact summary**
3. **Impact matrix** with item, source location, impact type, likely action, and confidence/evidence
4. **Tests and acceptance criteria to revisit**
5. **Questions and missing trace links**
6. **Recommended next steps**

Do not approve the change or invent downstream behavior. Keep decisions with the user and project stakeholders. Do not include private reference text.
