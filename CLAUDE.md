# JABIL Merrychef workspace

Workspace around the client repo. Not a git repo itself.

## Layout

- `menu-manager/`: client repo (Menu Connect, React + Electron). Real work happens here. Its own `CLAUDE.md` and `docs/` win over anything in this workspace.
- `meta/steam-progress/`: lead's finished project. Reference for gaps only. Never edit, never copy secrets or data from it.
- `meta/repos/`: clones of other Merrychef repos that read or write cookbook files. Changes only on `local/*` branches, never pushed. Never copy code or sample files into menu-manager. Entry points and open-question leads in `meta/docs/related-repos.md`.
  - `merrychef-ui-software/`: conneX oven UI (Qt). Real `.mccb` / `.mcsf` import and export.
  - `eikon-qts-starbucks/`, `eikon-qts-firmware/`: eikon oven firmware (STAR and general market). Real `.cbr` structs and limits; `Source/Release/*.cbr` factory cookbooks.
- `meta/oven-ui/`: conneX oven UI running in Docker (browser via noVNC, IO board emulator, folder as USB stick). Try `.mccb` import, export and editing on the real oven UI. Usage in its `README.md`.
- `meta/docs/`: workspace knowledge not (yet) in menu-manager.
  - `meta/docs/lead-answers.md`: lead's answers on repo setup, branches, layout. Binding.
  - `meta/docs/steam-progress-patterns.md`: lead's coding conventions seen in steam-progress, mapped onto menu-manager.
  - `meta/docs/proposals.md`: changes to raise with lead or open as PRs in menu-manager.
  - `meta/docs/pull-requests.md`: PR process and message format, with examples.
  - `meta/docs/related-repos.md`: other Merrychef repos, entry points, which open questions they may answer.
- `meta/project structure.pdf`: client material. Confidential. Never commit it or `.env` contents into menu-manager.
- Workspace root holds config files only. Never modify `menu-manager/` unless the task targets it.

## Working notes (`meta/tmp/`)

`meta/tmp/` is the shared scratchpad for in-progress tasks and research results; both the user and AI use it. Not in any repo.

- One folder per task: `meta/tmp/<ticket-id>-<slug>/` (example: `meta/tmp/140152-ui-controls/`). Use the MM/Azure work item id when there is one.
- Inside: `README.md` (status, scope, decisions, open questions), numbered notes (`01-topic.md`), and `assets/` or `img/` for files.
- If a task has a ticket id, check only its matching folder and read its `README.md`. Without a ticket id, do not scan all task folders. Keep relevant notes updated as work progresses.
- Put research results, Figma/Azure findings and drafts here, not in the workspace root and not in `menu-manager/` (unless the task targets it).
- Never store secrets or the `FIGMA_TOKEN` in notes.
- Do not delete or rewrite the user's notes; append or add new files.

## Task workflow

The user drives each step with a short prompt (in brackets). Without a prompt, stop after Build and report.

1. **Start** ("start work in <ticket>"): read the ticket, its parent and the parent's other children (what they already cover). Check whether the task needs the current branch's unmerged work; if not, branch `feature/<ticket>-<slug>` off updated `master`. Create `meta/tmp/<ticket>-<slug>/README.md` with the ticket text quoted.
2. **Plan**: split the ticket into its requirements and acceptance criteria, quoted verbatim. Map each to `docs/` (US-, Q-, traceability row). List gaps: what the milestone needs but the ticket misses, and what other tickets cover. Ask all design questions at once, each with a recommended default. Record the answers in the README.
3. **Build**: follow the code rules below. Tests for each requirement and each refused case. Update `docs/` and the traceability matrix. `pnpm verify`.
4. **Review** ("review my branch"): only `master...HEAD`. Findings ranked **Worth fixing**, **Low**, **Nits**, with file links. No edits until asked; "fix <group>" fixes that group only.
5. **Check** ("is everything done?"): quote each requirement and criterion verbatim, name the symbol and test that cover it, and state each gap plainly.
6. **Ticket** ("comment in ticket"): short HTML comment, usually what the PR added beyond the ticket.
7. **PR** ("do PR", "publish"): read and follow `meta/docs/pull-requests.md` (commit, draft, work item link, message, publish).
8. **Notes**: update the task README after each step. Change workspace `.md` files only when asked.

End every step's report by naming uncommitted or unpushed work. Beyond the ticket: ask first. If added, list it under the PR's `### Added` and offer a ticket comment; otherwise note it as follow-up in the README.

## Read only relevant context

- Start with this file and the task's target files. Search for symbols and direct dependencies; expand only when the code or requirement points to more context.
- Read `menu-manager/CLAUDE.md` and its docs only for tasks that target `menu-manager/`.
- Read `pull-requests.md` for any PR step.
- Read `lead-answers.md` for lead decisions, `steam-progress-patterns.md` only when menu-manager has no current convention, and `proposals.md` only for proposal work.
- Read `related-repos.md` for format work (`.mccb`, `.mcsf`, `.cbr`) or open format questions, then search only the named entry points in `meta/repos/`.
- Read other task notes only when the task depends on them. Do not scan or read unrelated projects, docs, or task folders.
- Use narrow file ranges and search results instead of dumping whole files. Keep unrelated requests in separate chats.

## External tools

- Azure Boards: https://dev.azure.com/WelBilt/Merrychef%20eikon/
  - Pass `--org https://dev.azure.com/WelBilt` on every `az boards` / `az repos` call. Global az default is another org. `work-item show|update` reject `--project`. PR commands: `meta/docs/pull-requests.md`.
  - Create, update, comment on, or move work items only when asked. Linking own PR to its ticket is always fine.
  - Comment: `az boards work-item update --id <id> --discussion '<html>'`.
- Figma: https://www.figma.com/design/ygVEyXfcjw6HnqWVedCAwt/Menu-Manager (file key `ygVEyXfcjw6HnqWVedCAwt`).
  - To read it, load `.env` here (`set -a; . ./.env; set +a`) and call REST API with header `X-Figma-Token: $FIGMA_TOKEN`. No Dev Mode, no MCP.
  - Never print the token. Never copy it into menu-manager.
  - Check before UI work. `menu-manager/docs/architecture.md` says no final Figma, so it is a reference, not a spec.
- FigJam: https://www.figma.com/board/0q05TxKUlv3dib5JKtyBfT/Menu_Manager (file key `0q05TxKUlv3dib5JKtyBfT`). Same token.
  - Source the Figma design was copied from. Also holds designer and customer discussion.
  - To find why a design looks the way it does or what the customer asked, search it. Discussion sits in sticky and text nodes, not in the comments API.

## Convention priority

1. menu-manager as it is now: its `CLAUDE.md`, `docs/` (ADRs, `architecture.md`, milestones), config, and existing code.
2. Lead's answers in `meta/docs/lead-answers.md`.
3. steam-progress patterns (`meta/docs/steam-progress-patterns.md`). Gap filler only, for things menu-manager does not decide yet.

- menu-manager conventions will change as it grows. Always check current menu-manager first. `steam-progress-patterns.md` is a snapshot and may be stale.
- When menu-manager starts deciding something that the patterns doc covers, menu-manager wins. Update or delete that section here.
- Never change menu-manager code or config just to match steam-progress.

## Code changes in menu-manager

Global "Code changes" rules apply (small reviewable diff, reuse first, one module per entity, logic apart from boilerplate, no unasked features). Here that means:

- Reuse first: domain types, `Result`/`Issue` helpers and validation in `packages/domain` before any new type, check or issue code. A type planned in `docs/` but missing in code: ask before adding.
- New code in `packages/formats`: schemas, pure per-entity mappers and the read/write wiring in separate files, grouped in subdirectories per format.
- Scope comes from the ticket and its `meta/tmp/<ticket>/README.md`. Work beyond the ticket follows "Task workflow" above.
- Spec wants more than the minimal slice (extra reports, fix-ups, UI): ask first, or build the slice and note the gap in `docs/` and the task README.
- Gallery demos stay debug dumps. Extend the existing demo with the new data; no new components or CSS unless asked.
- Before changing a design: check `docs/`, ticket and conventions. Name what breaks, offer the closest variant that breaks nothing.

### Functions

- Name tells the whole job. `mapX` maps, `validateX` validates, `readX` reads. Any extra step (validation, saving, reporting, fixing) gets its own function.
- One responsibility per function. Steps never call each other. One composing function wires them (eg. `readMccbCookbook` = read → map → validate).
- Steps exported, so demo and tests run them alone. Composing function keeps the contract `docs/` describe.
- Declarative pipeline: one line per step, named result per line, chain `Result` with `flatMapResult` / `mapResult`. No hand-written `if (!x.ok) return x` between steps when a helper fits.
  ```ts
  const pkg = await readMccbPackage(file);
  const imported = mapMccbPackage(pkg, options);
  const validated = flatMapResult(imported, (cookbook) => validateImport(cookbook, connexLimits));
  ```
- Return type tells truth. `Result` only when the step can fail; plain value otherwise. Expected failure is a `Result`, never a throw.
- Shared function does not fit a new caller: add a small function beside it that adapts input or output (eg. `validateImport` over `validateCookbook`). Never change the shared signature for one caller.
- Rules every format needs (validation, data rules) live in `packages/domain`, not in a format module.
- Tests call the step they test. Chain steps only where the test is about the combination.

## Commands

- From `menu-manager/`: `pnpm verify | typecheck | lint | format:check | test | build | smoke:desktop`; one package: `pnpm --filter @menu-connect/<pkg> test|typecheck`.
- Run AI validation commands in the running `menu-manager_devcontainer-dev-1` container, with
  working directory `/workspaces/menu-manager`: `docker exec -w /workspaces/menu-manager menu-manager_devcontainer-dev-1 <command>`.
- Run `pnpm` installs, tests, verification, builds, dev servers and manual UI checks in that
  container. Use host commands only to inspect or control the container.
- Dev servers from the workspace root: `pnpm --dir menu-manager --filter @menu-connect/web dev` (port 5173); `pnpm --dir menu-manager --filter @menu-connect/web preview --port 4173 --strictPort` (port 4173).

### Browser manual QA

- Prefer the shared browser page and Playwright for web UI QA. Do not use Computer Use for a web page when browser automation can reach it.
- For file-import flows, stub `window.showOpenFilePicker` with a synthetic `File` in the browser. Keep real-file and native-picker checks as separate manual evidence.
- VS Code Simple Browser's native picker is not reliable QA evidence: file dialogs can miss or interrupt automated selection. Do not treat that as an application import failure.
- Start stateful import scenarios from a fresh browser context or clear the `menu-connect` IndexedDB database. Verify persistence only after reload.
- Stop any dev server started for the task before reporting done.

## Rules
- steam-progress stack differs (MUI, React Router, TanStack Query, NestJS, Prisma). Copy patterns, not libraries. New dependency in menu-manager needs lead OK or an ADR.
- Run `pnpm verify` in `menu-manager/` before calling work done. Add `pnpm smoke:desktop` when `apps/desktop` changed.
- Branch per change off the default branch, or off the unmerged branch it depends on. Commit only when asked.
- New draft PRs always target `master`, even when the source branch was created from an unmerged branch.
- When a dependency PR merges, fetch, rebase the pending branch onto updated `master`, resolve conflicts against the merged result, run `pnpm verify`, and `push --force-with-lease`.
- Azure operations use CLI only. Never use Azure UI. If `az` cannot perform an operation, stop and give the user the exact manual action.
- Delete merged branch refs only after pending PRs have been rebased and no active PR targets them.
- Dev container is personal. Never mention `.devcontainer` or the dev container in commits, PRs, tickets, or menu-manager code and docs.
- Real cookbook files (from customer or QA) never go into menu-manager. Tests on them stay in `meta/tmp/<ticket>/`, unless the ticket asks for one in the repo.
- Repo test on real files: name the files by file name (as in `docs/sources.md`), take their folder from an environment variable, skip without it. Keep it generic and OS independent: no absolute, user or `meta/` paths, no OS-specific commands. Commits and PRs may say which files it passed on. Docs hold design facts and concepts only.
- Reference Azure tickets as hyperlinks in chat, docs, and PR descriptions: `[140288](https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/140288)`. Substitute the ticket ID.
- Workspace docs here are drafts. Knowledge the team needs moves into `menu-manager/docs` via PR, then gets deleted here.
