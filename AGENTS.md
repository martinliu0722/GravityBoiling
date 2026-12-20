## Agent skills

### Issue tracker

Issues and specs are tracked in local Markdown under `.scratch/`. See [issue-tracker.md](docs/agents/issue-tracker.md).

### Triage labels

Use the five default triage labels. See [triage-labels.md](docs/agents/triage-labels.md).

### Domain docs

Use a single context rooted in this workspace. See [domain.md](docs/agents/domain.md).

### G4 Fluent project state

Before changing the G4 Fluent case, read [g4-progress.md](docs/agents/g4-progress.md). It records the current deliverables, verified state, known numerical limitations, and Fluent/UDF pitfalls. Use the case-specific [README.md](case_4_one_plate/G4_boiling/README.md) for commands and file-level details.

When a run changes the project state, update `docs/agents/g4-progress.md` with the date, command or journal, result, and remaining uncertainty. Keep raw evidence in the G4 directory and link to it from the progress note.
