# SA Document Tools

A prototype Claude Code plugin for common Systems Analyst document work. It provides three manually invoked skills:

- `sa-doc-analyzer` analyzes existing documents and reports source-backed facts, gaps, conflicts, assumptions, and questions.
- `sa-doc-drafter` creates requirements, API specifications, architecture decision records, or test plans from a brief.
- `sa-doc-editor` updates an existing document while preserving its terminology and unrelated sections.

The prototype uses Markdown as its output format. It accepts Markdown and UTF-8 plain text as source files. It does not convert or round-trip edit DOCX, PDF, spreadsheets, or slide decks.

## Confidential ClaudeDocs reference

Every skill attempts to load one private ClaudeDocs text file before doing its work. The location is configured separately on each machine; the repository contains no real path or private content.

Claude Code sends prompts and model context to the configured model provider. Loading this reference puts its contents into that context and may place them in the Claude Code session transcript. The helper does not make network calls or save the source to disk, but it cannot keep loaded content local. Review [Claude Code data usage](https://code.claude.com/docs/en/data-usage) and confirm that the provider and account policy are approved for the reference before enabling it.

In PowerShell, configure the current shell before starting Claude Code:

```powershell
$env:SA_CLAUDE_DOCS_PATH = 'C:\path\on\this\machine\ClaudeDocs.md'
$env:SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT = '1'
py -3 --version
claude --plugin-dir .
```

In Bash:

```bash
export SA_CLAUDE_DOCS_PATH='/path/on/this/machine/ClaudeDocs.md'
export SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1
python3 --version
claude --plugin-dir .
```

Use Python 3.9 or later. Set `SA_CLAUDE_DOCS_PATH` to the absolute path of one UTF-8 Markdown or plain-text file; an extensionless text file is also accepted. A directory, symbolic link or reparse point in any path component, UNC path, remote Windows drive, unsupported file type, unreadable file, or file larger than 1 MiB is rejected. On POSIX systems, the helper cannot reliably detect every network-mounted filesystem, so configure a local file path. The loader checks `SA_CLAUDE_DOCS_ALLOW_MODEL_CONTEXT=1` before inspecting or opening the file. If either variable is absent or invalid, each skill stops before reading ClaudeDocs.

Leave the opt-in unset unless your organization's approved model provider may process this content. If the content must never leave the machine, do not enable these skills with a hosted model endpoint.

The skills are manual-only because of the private reference. They do not run automatically based on a prompt. After starting Claude Code with this plugin, invoke one explicitly:

```text
/sa-document-tools:sa-doc-analyzer path/to/requirements.md
/sa-document-tools:sa-doc-drafter requirements Draft from examples/briefs/workshop-booking-brief.md
/sa-document-tools:sa-doc-editor path/to/requirements.md Clarify the acceptance criteria
```

Analyzer requires at least one existing document. Drafter requires a brief and creates `docs/drafts/<topic>.md` unless an output path is supplied. It will not overwrite an existing draft. Editor requires both a target document and change instructions.

## Demo walkthroughs

### Analyze

Run the analyzer on the sample requirements document:

```text
/sa-document-tools:sa-doc-analyzer examples/outputs/workshop-booking-requirements.md
```

The expected style and findings are shown in `examples/outputs/workshop-booking-analysis.md`.

### Edit

Make a working copy of `examples/outputs/workshop-booking-requirements.md` at `docs/drafts/workshop-booking-to-edit.md`, then invoke:

```text
/sa-document-tools:sa-doc-editor docs/drafts/workshop-booking-to-edit.md Apply the change request in examples/edits/workshop-booking-change-request.md
```

The expected change summary is in `examples/outputs/workshop-booking-edit-summary.md`. The example asks for a positive whole-number seat count and rejects zero, negative, or fractional values; unrelated content should remain unchanged.

### Draft

Use the sample brief to create a new requirements document:

```text
/sa-document-tools:sa-doc-drafter requirements Draft from examples/briefs/workshop-booking-brief.md docs/drafts/workshop-booking-draft.md
```

The sample result is `examples/outputs/workshop-booking-requirements.md`.

## Included document types

Templates are in `templates/`:

- `requirements.md`
- `api-spec.md`
- `adr.md`
- `test-plan.md`

The drafter uses `scripts/validate_sa_markdown.py` to check that required headings are present. This is a structural check; it does not verify content, factual accuracy, or requirement quality.

The examples under `examples/` are fictional and contain no ClaudeDocs reference content.
