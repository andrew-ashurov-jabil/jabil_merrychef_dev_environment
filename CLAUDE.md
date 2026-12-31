# JABIL Merrychef workspace

Workspace around the client repo. Not a git repo itself.

## Layout

- `menu-manager/`: client repo (Menu Connect, React + Electron). Real work happens here. Its own `CLAUDE.md` and `docs/` win over anything in this workspace.
- `meta/steam-progress/`: legacy reference project. Inspect only as a last resort when explicit task requirements demand it. Never edit, never copy secrets or data from it.
- `meta/repos/`: clones of other Merrychef repos that read or write cookbook files. Changes only on `local/*` branches, never pushed. Never copy code or sample files into menu-manager. Entry points and open-question leads in `meta/docs/related-repos.md`.
  - `merrychef-ui-software/`: conneX oven UI (Qt). Real `.mccb` / `.mcsf` import and export.
  - `eikon-qts-starbucks/`, `eikon-qts-firmware/`: eikon oven firmware (STAR and general market). Real `.cbr` structs and limits; `Source/Release/*.cbr` factory cookbooks.
- `meta/oven-ui/`: conneX oven UI running in Docker (browser via noVNC, IO board emulator, folder as USB stick). Try `.mccb` import, export and editing on the real oven UI. Usage in its `README.md`.
- `meta/ai/`: AI-maintained support instructions split by task type.
- `meta/docs/`: manually maintained workspace knowledge not (yet) in menu-manager.
  - `meta/docs/lead-answers.md`: lead's answers on repo setup, branches, layout. Binding.
  - `meta/docs/steam-progress-patterns.md`: legacy patterns from steam-progress. Last resort only; menu-manager now has its own conventions.
  - `meta/docs/proposals.md`: changes to raise with lead or open as PRs in menu-manager.
  - `meta/docs/pull-requests.md`: PR process and message format, with examples.
  - `meta/docs/related-repos.md`: other Merrychef repos, entry points, which open questions they may answer.
- `meta/project structure.pdf`: client material. Confidential. Never commit it or `.env` contents into menu-manager.
- Workspace root holds config files only. Never modify `menu-manager/` unless the task targets it.

## Load task instructions

Read this file first, then only the relevant instruction file:

- Ticket, planning, build, review, or task notes: `meta/ai/workflow.md`.
- Azure Boards, Figma, or FigJam: `meta/ai/external-tools.md`.
- Any `menu-manager/` code, QA, or repository operation: `meta/ai/menu-manager.md`.

Read manually maintained files only when the task needs them:

- `menu-manager/CLAUDE.md` and `menu-manager/docs/` for tasks targeting `menu-manager/`.
- `meta/docs/pull-requests.md` for a PR step.
- `meta/docs/lead-answers.md` for lead decisions.
- `meta/docs/steam-progress-patterns.md` only as a last resort when `menu-manager/` code, `menu-manager/docs/`, and lead answers do not resolve the question. Do not inspect `meta/steam-progress/` unless the task explicitly requires it.
- `meta/docs/proposals.md` only for proposal work.
- `meta/docs/related-repos.md` for format work or open format questions, then search only its named entry points in `meta/repos/`.

## Always apply

- Start with the task's target files. Search for symbols and direct dependencies. Expand only when code or requirements point to more context.
- Read other task notes only when the task depends on them. Do not scan unrelated `meta/tmp/` folders.
- Use narrow file ranges and search results instead of dumping whole files.
- Keep unrelated requests in separate chats.
- Workspace docs in `meta/` are drafts. Move team knowledge into `menu-manager/docs` through a PR, then delete the local draft.
