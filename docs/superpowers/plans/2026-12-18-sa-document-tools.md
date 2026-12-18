# SA Document Tools Prototype Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and publish a local-loadable Claude Code plugin with three SA document skills and a guarded, per-machine private-reference reader.

**Architecture:** Package `sa-doc-analyzer`, `sa-doc-drafter`, and `sa-doc-editor` as plugin skills. A Python standard-library helper loads the private reference only when a machine-local path and explicit model-context opt-in are set. Markdown templates and a non-mutating validator support four example SA document types.

**Tech Stack:** Claude Code plugin manifest, Markdown, Python 3 standard library, Git.

**Spec:** `docs/superpowers/specs/2026-12-18-sa-document-tools-design.md`

## Global Constraints

- A per-machine `SA_CLAUDE_DOCS_PATH` identifies one private text file; never put the actual private path or contents in tracked files.
- Require `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` before reading private context; otherwise stop before access.
- The helper makes no network API calls, rejects UNC and remote Windows drives, and writes no source content to disk; portable code cannot reliably identify every network-mounted POSIX path. Claude Code still sends loaded context to its configured model provider and stores session context according to its own policies.
- Analyze and edit require a source document; draft requires a brief and writes to `docs/drafts/<topic>.md` unless the user supplies another output path.
- Markdown and plain text are the supported prototype input formats; Markdown is the output format.
- The validator checks required headings only and never changes a document.
- Do not add or run tests or automated validation commands in this task.

## Review Focus

Review these conditions by reading the implementation and diff; no automated tests are added or run:

- Missing consent or path: private files must not be read.
- A configured directory, symbolic link/reparse point in any path component, UNC path, or remote Windows drive: the helper must stop without reading it.
- Files too large or not valid UTF-8: the helper must stop instead of silently truncating or corrupting content.
- Missing source document, brief, or requested edit: the relevant skill must ask for the missing input.

---

### Task 1: Plugin manifest and guarded private-context reader

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `scripts/load_private_context.py`

**Interfaces:**
- Consumes: `SA_CLAUDE_DOCS_PATH`, `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT`.
- Produces: a read-only CLI that prints one private Markdown/plain-text/extensionless text file to stdout only after both settings pass; exits nonzero with an actionable message otherwise.

- [x] Add plugin metadata for `sa-document-tools`, version `0.1.0`, and a concise description.
- [x] Implement the loader for one explicit text file, rejecting directories, symlink/reparse path components, UNC paths, and remote Windows drives; use a bounded, descriptor-based read with strict UTF-8 decoding and no network API or file writes.
- [x] Review the code path to confirm consent is checked before opening any private file and diagnostics do not print the configured absolute path or file contents.

### Task 2: SA templates and Markdown heading validator

**Files:**
- Create: `templates/requirements.md`
- Create: `templates/api-spec.md`
- Create: `templates/adr.md`
- Create: `templates/test-plan.md`
- Create: `scripts/validate_sa_markdown.py`

**Interfaces:**
- Consumes: a document type (`requirements`, `api-spec`, `adr`, or `test-plan`) and a Markdown file path.
- Produces: a non-mutating report listing missing required headings and a success/failure exit status.

- [x] Define practical, concise required headings for each template using the document types named in the spec.
- [x] Implement case-insensitive Markdown heading checks with Python's standard library; do not attempt semantic or factual validation.
- [x] Review that the validator only reads the requested file and never writes to it.

### Task 3: Three Claude Code skills

**Files:**
- Create: `skills/sa-doc-analyzer/SKILL.md`
- Create: `skills/sa-doc-drafter/SKILL.md`
- Create: `skills/sa-doc-editor/SKILL.md`

**Interfaces:**
- Each skill invokes the private-context loader before its work and stops if the helper reports missing configuration or consent.
- Analyzer consumes source paths and produces a source-grounded analysis.
- Drafter consumes a brief plus optional reference documents and produces a Markdown file.
- Editor consumes an existing document path plus change instructions and updates that file while preserving unrelated content.

- [x] Write analyzer workflow: require source document paths; return purpose/audience, outline, cited facts, gaps, conflicts, assumptions, and questions.
- [x] Write drafter workflow: require a brief; select the matching template; label assumptions; validate headings; save at the requested path or `docs/drafts/<topic>.md`.
- [x] Write editor workflow: require a target file and change request; preserve established terms and unrelated sections; summarize edits and unresolved ambiguity.
- [x] In all three skills, treat private source content as sensitive context, avoid unnecessary quotations, and never claim its contents remained local after loading.

### Task 4: Examples and usage documentation

**Files:**
- Create: `README.md`
- Create: `examples/briefs/workshop-booking-brief.md`
- Create: `examples/edits/workshop-booking-change-request.md`
- Create: `examples/outputs/workshop-booking-requirements.md`
- Create: `examples/outputs/workshop-booking-analysis.md`
- Create: `examples/outputs/workshop-booking-edit-summary.md`

- [x] Document plugin loading, Python 3 setup, per-machine path configuration, and explicit consent configuration without including a real private path.
- [x] Explain that loaded context is sent to the configured model provider and may appear in Claude Code session history; include the fail-closed behavior.
- [x] Add a fictional, non-sensitive brief and a sample Markdown result demonstrating traceable assumptions and required headings.
- [x] Document invocations and expected inputs/outputs for all three skills.

### Task 5: Review, commit, and push

**Files:**
- Review all files created in Tasks 1–4.

- [x] Review `git status` and the diff to ensure only the prototype and its design/plan documents are included and no machine-specific path or secret content appears.
- [x] Commit the prototype on the repository's current branch.
- [x] Push that branch to `origin` and record the resulting commit and remote branch.
