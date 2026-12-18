---
name: test-design
description: Derive traceable manual test scenarios from approved software requirements and acceptance criteria.
disable-model-invocation: true
---

# Design requirement-based test scenarios

Use this skill when the user needs manual test scenarios or acceptance checks derived from requirements, user stories, or a specification.

## Required first step: load the private reference

Before reading project documents or designing scenarios, load the configured ClaudeDocs reference through the bundled helper. This intentionally places its text in Claude Code's model context.

- In Windows PowerShell, run `py -3 (Join-Path $env:CLAUDE_PLUGIN_ROOT 'scripts/load_private_context.py')`.
- In Bash, run `python3 "$CLAUDE_PLUGIN_ROOT/scripts/load_private_context.py"`.
- If the command fails, stop. Explain that the user must configure `SA_CLAUDE_DOCS_PATH` and set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only when the configured model provider is approved for this content.
- The path must identify one text file. Never bypass the helper or read the configured private path directly.
- Treat ClaudeDocs as confidential guidance. Apply relevant guidance without quoting it, exposing its path, or copying it into generated scenarios.

## Start the conversation

The user can invoke this skill with `/sa-doc:test-design` and no arguments. After the private reference loads:

1. Check the conversation and workspace for approved or current requirements and acceptance criteria.
2. If no source is available, ask the user to attach it, paste it, or provide an accessible path.
3. Ask for a target test level, environment, or output format only when its absence would change the scenarios. Otherwise use the defaults below and state any assumptions.
4. Ask focused questions when expected behavior is unspecified and cannot be represented as an open question. Wait for the user's answer when necessary.

Ask in the user's language. Do not ask again for information already in the conversation or source documents.

## Workflow

1. Identify requirement IDs, user roles, preconditions, business rules, acceptance criteria, and stated constraints. Preserve existing identifiers.
2. Create scenarios only from stated or confirmed behavior. If a requirement is provisional or ambiguous, label related cases **Draft** and list the question instead of inventing an expected result.
3. Where applicable to the stated behavior, cover normal flow, invalid input, boundaries, permissions, state transitions, duplicate or missing data, and failure handling. Do not add irrelevant categories to pad coverage.
4. Make every expected result observable. Link each scenario to its requirement or acceptance criterion. If no traceable ID exists, identify the source heading and mark the link as provisional.
5. Separate functional scenarios from performance, security, or other quality checks. Include a measurable threshold only when the source defines one.
6. If the user did not request a different format, save a Markdown file to `docs/drafts/<topic>-test-scenarios.md`. Create the parent directory if needed; never overwrite an existing file. Ask for another path if the destination exists.
7. Do not execute tests. This skill designs scenarios; a tester or user decides when and where to run them.

## Output format

Include a short scope and assumptions section, then a table with:

- **Test ID**
- **Requirement / source**
- **Scenario and type**
- **Preconditions and test data**
- **Steps**
- **Expected result**
- **Status** (Ready or Draft)

Report uncovered requirements and clarification questions after the table. Tell the user where the file was saved and which cases need confirmation. Do not include private reference text.
