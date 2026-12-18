# SA Document Tools: Prototype Design

## Intent

Create a small Claude Code plugin that gives Systems Analysts repeatable workflows for analyzing, drafting, and editing software project documents. The repository is currently empty, so this prototype establishes its first structure and conventions.

## Goals

- Package eight manually invoked skills in plugin `sa-doc`: `analyze`, `draft`, `edit`, `elicitation`, `review`, `impact`, `test-design`, and `process-map`.
- Let SA invoke each skill without arguments. Each skill checks the current conversation for inputs, asks only for missing information, and waits for required answers.
- Focus the added workflows on meeting-to-requirements, requirement quality review, change impact, test scenario design, and process mapping.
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

### `elicitation`

- Convert discovery notes, workshop transcripts, and source documents into confirmed facts, provisional requirement candidates, business rules, decisions, actions, assumptions, and open questions.
- Preserve source locations, uncertainty, and attribution. Never invent owners, due dates, or approved decisions.
- Save a Markdown artifact to `docs/drafts/<topic>-elicitation.md` by default without overwriting an existing file.

### `review`

- Review requirements, stories, and acceptance criteria for need, clarity, atomicity, completeness, verifiability, traceability, duplication, and conflicts.
- Return findings with priority, source location, impact, and a question or grounded suggested rewrite. Do not edit the source by default.
- Do not treat missing context as a defect unless the scope or source establishes that it is required.

### `impact`

- Trace a proposed change through supplied project documents and identify direct, potential, and unverified impacts.
- Include related requirements, processes, roles, interfaces, data, acceptance criteria, and tests where the project evidence supports those links.
- Return the impact matrix in chat without modifying files or claiming exhaustive coverage when links or sources are missing.

### `test-design`

- Derive manual test scenarios from requirements and acceptance criteria, including source links, preconditions, test data, steps, and observable expected results.
- Cover normal, boundary, invalid, permission, state-transition, and failure cases only when relevant to the stated behavior.
- Mark cases that depend on unresolved requirements as draft; do not execute tests or invent expected behavior.
- Save a Markdown artifact to `docs/drafts/<topic>-test-scenarios.md` by default without overwriting an existing file.

### `process-map`

- Convert process descriptions into Mermaid As-Is or To-Be flowcharts, retaining evidence, actors, decisions, branches, and end states.
- Mark unknown steps and branches as open questions rather than inventing behavior.
- State that the output is a Mermaid flowchart, not a formal BPMN diagram. Save to `docs/drafts/<topic>-process-map.md` by default without overwriting an existing file.

## Workflow coverage rationale

The added skills map to IIBA business-analysis tasks such as elicitation, requirements lifecycle management, requirements analysis, and solution evaluation ([IIBA task areas](https://www.iiba.org/knowledgehub/the-business-analysis-standard/5-applying-business-analysis-tasks/5-3-business-analysis-knowledge-areas/)). The Systems Analyst role also commonly includes bridging business and IT, producing diagrams, modeling data/processes, testing, and supporting users ([U.S. Bureau of Labor Statistics](https://www.bls.gov/ooh/computer-and-information-technology/computer-systems-analysts.htm)). User needs and acceptance criteria should be evidence-based and traceable ([GOV.UK user needs](https://www.gov.uk/service-manual/user-research/start-by-learning-user-needs), [GOV.UK user stories](https://www.gov.uk/service-manual/agile-delivery/writing-user-stories)). Requirement quality and change propagation use necessary, clear, achievable, traceable, verifiable, and complete as review prompts ([INCOSE requirements management](https://www.incose.org/wp-content/uploads/legacy/TWG-Documents/003-requirements-management-and-se-pamphlet.pdf)).

## Constraints and implementation calls

- Use Claude Code's plugin layout with `.claude-plugin/plugin.json` and skills under `skills/`.
- Keep instructions and templates in Markdown. The helper uses only the Python standard library; it checks required headings, not factual correctness or writing quality.
- Treat Markdown and plain text as the supported prototype inputs and Markdown as the output format. Office and PDF conversion is deferred until a real sample workflow shows which formats are needed.
- The plugin adds no external APIs or credentials; model access follows the user's existing Claude Code provider configuration.
- Provide sample inputs and expected outputs for the initial document workflows so the demo can be followed by another analyst.
- Read the single private reference file from a machine-local `SA_CLAUDE_DOCS_PATH` setting. If it is unset, points to a directory, or is unreadable, stop and ask for configuration instead of guessing a path.
- Require `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` before reading the private reference. If it is unset, do not read the file and explain that loaded content enters the model context.
- The plugin and helper must not write the private reference or its path into the repository, sample documents, or helper-created files. Use only task-relevant content and avoid copying protected text into generated documents unless the user explicitly requests it. A read is still included in Claude Code's session context and local transcript.
- The private-reference helper performs no network calls and writes no private content to disk. Claude Code still sends the loaded context to the configured model provider and stores session data according to that provider and account's settings.
- Reject UNC paths, remote Windows drives, and symbolic links or reparse points in any path component. Portable code cannot reliably identify every network-mounted filesystem on POSIX; configure a local file path there.

## Private-context handling

The user described the ClaudeDocs source as highly confidential. The plugin will therefore default to not reading it. Each machine must set `SA_CLAUDE_DOCS_PATH` to the single private text file and explicitly set `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` only after the model provider is approved for that content. A directory path is rejected so the helper cannot sweep unrelated private documents into the model context. Local file access does not make the content local-only: Claude Code sends prompts and model context to the configured provider, and local session transcripts are stored in plaintext. The plugin cannot promise that private content stays on the machine.

## Success criteria

- A Claude Code user can invoke all eight `/sa-doc:<skill>` commands without arguments; each asks for required inputs when they are missing.
- The elicitation, review, impact, test-design, and process-map workflows keep source facts separate from assumptions and preserve unresolved questions.
- Review and impact analysis do not modify source documents by default; test-design does not run tests.
- The sample workflows produce outputs that use the relevant template, make assumptions visible, and distinguish source facts from analysis.
- The validator reports missing required Markdown headings without changing the document.
- Each skill reads the configured private reference only after both local settings are present; without them, it stops before accessing the private source.

## Left to the builder

- Final template and sample content details, following Claude Code conventions.
- The first version of each template and a small set of representative example documents.
- Script interface and heading matching details, provided they remain dependency-free and do not alter files.
- README instructions for local installation and running the demo.
