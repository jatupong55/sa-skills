---
name: process-map
description: Turn process descriptions and source documents into traceable As-Is or To-Be Mermaid flowcharts and clarification questions.
disable-model-invocation: true
---

# Create an SA process map

Use this skill when the user needs to understand or document a business process, compare its current and proposed states, or prepare a process diagram for stakeholder review.

## Required first step: load the private reference

Before reading project documents or mapping the process, load the configured ClaudeDocs reference through the bundled helper. This intentionally places its text in Claude Code's model context.

- In Windows PowerShell, run `py -3 (Join-Path $env:CLAUDE_PLUGIN_ROOT 'scripts/load_private_context.py')`.
- In Bash, run `python3 "$CLAUDE_PLUGIN_ROOT/scripts/load_private_context.py"`.
- If the command fails, stop. Explain that the user must configure `SA_CLAUDE_DOCS_PATH` and set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only when the configured model provider is approved for this content.
- The path must identify one text file. Never bypass the helper or read the configured private path directly.
- Treat ClaudeDocs as confidential guidance. Apply relevant guidance without quoting it, exposing its path, or copying it into generated diagrams.

## Start the conversation

The user can invoke this skill with `/sa-doc:process-map` and no arguments. After the private reference loads:

1. Check the conversation and workspace for process notes, policy documents, or existing diagrams.
2. If the process is missing, ask which process they want to map and invite them to attach notes or describe its steps.
3. Ask whether the user wants **As-Is**, **To-Be**, or a comparison only when that cannot be inferred from the request or sources.
4. Ask for missing actors, start/end conditions, or decision outcomes only when needed to produce a meaningful map. Otherwise mark them unknown and list questions.

Ask in the user's language. Do not repeat questions answered by the supplied sources.

## Workflow

1. Read only the supplied process sources and related documents needed to clarify roles or rules. Record source locations for steps where possible.
2. Separate documented steps from assumptions and proposed changes. Never silently add a role, policy, decision branch, exception, or system behavior.
3. Map the process as a Mermaid flowchart with a clear start, ordered activities, decision points, branch labels, and end states. Use role names from the sources; use Mermaid subgraphs for role grouping when helpful.
4. If an outcome or branch is unknown, mark it as `TBD` in the map and add a focused question. Do not guess the branch.
5. For an As-Is/To-Be comparison, produce separate diagrams and a concise list of changes between them.
6. This skill produces Mermaid flowcharts, not formal BPMN. If formal BPMN is required, explain the limit and provide the structured process information for transfer to a BPMN tool.
7. If the user did not request a different output, save a Markdown file to `docs/drafts/<topic>-process-map.md`. Create the parent directory if needed; never overwrite an existing file. Ask for another path if the destination exists.

## Output format

Include:

1. **Process scope and state** (As-Is or To-Be)
2. **Sources and assumptions**
3. **Mermaid diagram**
4. **Exceptions and unresolved branches**
5. **Questions for stakeholder confirmation**

Tell the user where the file was saved and which parts need confirmation. Do not include private reference text.
