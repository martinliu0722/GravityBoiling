# Issue tracker

Track issues and specs in local Markdown under `.scratch/`.

- Use `.scratch/<feature>/spec.md` for the spec.
- Save each ticket in `.scratch/<feature>/issues/<NN>-<slug>.md`, starting at `01`.
- Record triage status on a `Status:` line near the top and append discussion under `## Comments`.
- Publish specs and tickets at their respective paths. Fetch tickets by path or by number within the current feature.

## Wayfinding

- Keep notes, decisions, and open questions in `.scratch/<effort>/map.md`.
- Record each child ticket's `Type:` and `Status:` in its issue file. The supported types are `research`, `prototype`, `grilling`, and `task`.
- Use `Blocked by: NN, NN` for dependencies. A ticket is unblocked when all listed tickets are resolved.
- Pick the lowest-numbered open, unclaimed, unblocked ticket. Set `Status: claimed` before starting.
- To resolve a ticket, append its answer under `## Answer`, set `Status: resolved`, and link the decision from `map.md`.
