# Menu manager

## Convention priority

1. menu-manager as it is now: its `CLAUDE.md`, `docs/` (ADRs, `architecture.md`, milestones), config, and existing code.
2. Lead's answers in `meta/docs/lead-answers.md`.
3. Only if 1 and 2 do not answer the question: `meta/docs/steam-progress-patterns.md` as a legacy last-resort reference.

- menu-manager conventions will change as it grows. Always check current menu-manager first. `steam-progress-patterns.md` is a snapshot and may be stale.
- Do not read `steam-progress-patterns.md` or inspect `meta/steam-progress/` during normal menu-manager work.
- When menu-manager decides something that the patterns doc covers, menu-manager wins.
- Never change menu-manager code or config just to match steam-progress.

## Code changes

Global "Code changes" rules apply (small reviewable diff, reuse first, one module per entity, logic apart from boilerplate, no unasked features). Here that means:

- Reuse first: domain types, `Result`/`Issue` helpers and validation in `packages/domain` before any new type, check or issue code. A type planned in `docs/` but missing in code: ask before adding.
- New code in `packages/formats`: schemas, pure per-entity mappers and the read/write wiring in separate files, grouped in subdirectories per format.
- Scope comes from the ticket and its `meta/tmp/<ticket>/README.md`. Work beyond the ticket follows the task workflow.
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
- Run AI validation commands in the running `menu-manager_devcontainer-dev-1` container, with working directory `/workspaces/menu-manager`: `docker exec -w /workspaces/menu-manager menu-manager_devcontainer-dev-1 <command>`.
- Run `pnpm` installs, tests, verification, builds, dev servers and manual UI checks in that container. Use host commands only to inspect or control the container.
- Dev servers from the workspace root: `pnpm --dir menu-manager --filter @menu-connect/web dev` (port 5173); `pnpm --dir menu-manager --filter @menu-connect/web preview --port 4173 --strictPort` (port 4173).

## Browser manual QA

- Prefer the shared browser page and Playwright for web UI QA. Do not use Computer Use for a web page when browser automation can reach it.
- For file-import flows, stub `window.showOpenFilePicker` with a synthetic `File` in the browser. Keep real-file and native-picker checks as separate manual evidence.
- VS Code Simple Browser's native picker is not reliable QA evidence: file dialogs can miss or interrupt automated selection. Do not treat that as an application import failure.
- Start stateful import scenarios from a fresh browser context or clear the `menu-connect` IndexedDB database. Verify persistence only after reload.
- Stop any dev server started for the task before reporting done.

## Repository rules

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
