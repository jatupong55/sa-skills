# SA Document Tools: Prototype Design

## Intent

Create a small Claude Code plugin that gives Systems Analysts repeatable workflows for analyzing, drafting, and editing software project documents. The repository is currently empty, so this prototype establishes its first structure and conventions.

## Goals

- Package three skills in plugin `sa-doc`: `analyze`, `draft`, and `edit`, yielding short commands `/sa-doc:analyze`, `/sa-doc:draft`, and `/sa-doc:edit`.
- Make required inputs explicit. Analyze and edit require an existing document path. Draft requires a brief; source documents and templates are optional.
- Ground analysis and edits in the supplied source. Cite section headings or quote short excerpts when identifying facts, gaps, or conflicts.
- Use common SA outputs for examples: requirements, API specifications, architecture decision records, and test plans.
- Have each skill consult the user's private ClaudeDocs reference at the start of its workflow.
- Resolve the reference location per machine through a local setting; never bake a machine-specific path into the shared plugin.
- Keep private-reference loading disabled until both a local path and an explicit local opt-in are present.
- Produce Markdown as the initial authoring format, with reusable templates and checklists.
- Include a small, dependency-free validator for required Markdown sections where a document type has a defined template.
- Make the plugin easy to load locally in Claude Code for a first-hand demo.

## Non-goals

- Full document conversion or round-trip editing for DOCX, PDF, spreadsheets, or presentation files.
- Connecting to external repositories, ticketing systems, cloud storage, or MCP services.
- Publishing to a public marketplace or setting up release automation.
- Replacing the analyst's decisions; assumptions and unresolved questions must remain visible.

## Approaches considered

1. **Standalone prompt-only skills.** Fastest to write and no runtime dependencies, but offers no single installable package and little deterministic checking.
2. **A plugin containing skills, templates, and a small helper.** Keeps the core workflow in `SKILL.md`, packages the demo as one installable unit, and uses a dependency-free script only for repeatable Markdown section checks. This is the selected approach because it makes the first demo easy to try while keeping checks predictable.
3. **A full plugin with agents, hooks, and document-conversion services.** Could automate more formats and stages, but adds setup and maintenance before the SA workflows have been tried.

## Prototype behavior

### `analyze`

- Can be invoked without arguments. Requires one or more source documents; if none are available, ask the analyst to attach a document or provide an accessible path, then wait.
- Return a concise purpose and audience summary, document outline, key facts with source locations, missing or conflicting information, and questions for the analyst.
- Distinguish source-backed facts from interpretation and assumptions.

### `draft`

- Can be invoked without arguments. Requires a brief or a clear request; if missing, ask what document is needed and accept a brief, notes, or answers in chat.
- Ask about missing information when it would materially change the document; otherwise label assumptions.
- Draft in Markdown using the selected document type's template. Run the section validator when that type has a template, and report any missing required sections.
- Write the draft to `docs/drafts/<topic>.md` by default; honor an output path supplied by the user.

### `edit`

- Can be invoked without arguments. Requires an existing document and a requested change; ask for whatever is missing, then wait before editing.
- Preserve unrelated content and the document's established terminology and structure.
- Apply the requested edits to the file, then summarize the changes and flag any remaining ambiguity. Do not invent facts to make the document appear complete.

## Constraints and implementation calls

- Use Claude Code's plugin layout with `.claude-plugin/plugin.json` and skills under `skills/`.
- Keep instructions and templates in Markdown. The helper uses only the Python standard library; it checks required headings, not factual correctness or writing quality.
- Treat Markdown and plain text as the supported prototype inputs and Markdown as the output format. Office and PDF conversion is deferred until a real sample workflow shows which formats are needed.
- The plugin adds no external APIs or credentials; model access follows the user's existing Claude Code provider configuration.
- Provide sample inputs and expected outputs for the three workflows so the demo can be followed by another analyst.
- Read the single private reference file from a machine-local `SA_CLAUDE_DOCS_PATH` setting. If it is unset, points to a directory, or is unreadable, stop and ask for configuration instead of guessing a path.
- Require `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` before reading the private reference. If it is unset, do not read the file and explain that loaded content enters the model context.
- The plugin and helper must not write the private reference or its path into the repository, sample documents, or helper-created files. Use only task-relevant content and avoid copying protected text into generated documents unless the user explicitly requests it. A read is still included in Claude Code's session context and local transcript.
- The private-reference helper performs no network calls and writes no private content to disk. Claude Code still sends the loaded context to the configured model provider and stores session data according to that provider and account's settings.
- Reject UNC paths, remote Windows drives, and symbolic links or reparse points in any path component. Portable code cannot reliably identify every network-mounted filesystem on POSIX; configure a local file path there.

## Private-context handling

The user described the ClaudeDocs source as highly confidential. The plugin will therefore default to not reading it. Each machine must set `SA_CLAUDE_DOCS_PATH` to the single private text file and explicitly set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only after the model provider is approved for that content. A directory path is rejected so the helper cannot sweep unrelated private documents into the model context. Local file access does not make the content local-only: Claude Code sends prompts and model context to the configured provider, and local session transcripts are stored in plaintext. The plugin cannot promise that private content stays on the machine.

## Success criteria

- A Claude Code user can install the plugin and invoke `/sa-doc:analyze`, `/sa-doc:draft`, or `/sa-doc:edit` without arguments.
- Analyze and edit ask for a source document when none is provided; draft can begin from a brief without an existing document.
- The sample workflows produce outputs that use the relevant template, make assumptions visible, and distinguish source facts from analysis.
- The validator reports missing required Markdown headings without changing the document.
- Each skill reads the configured private reference only after both local settings are present; without them, it stops before accessing the private source.

## Left to the builder

- Final template and sample content details, following Claude Code conventions.
- The first version of each template and a small set of representative example documents.
- Script interface and heading matching details, provided they remain dependency-free and do not alter files.
- README instructions for local installation and running the demo.
