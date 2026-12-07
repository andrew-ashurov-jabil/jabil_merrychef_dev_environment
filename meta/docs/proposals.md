# Proposals for menu-manager

Each: small PR or question for lead. Order = suggested order.

## P1. Git hooks (lead said yes)

Status: minimal version in menu-manager working tree, uncommitted. simple-git-hooks, one `pre-push`: `pnpm verify && pnpm smoke:desktop`. No pre-commit, no lint-staged, no custom scripts. Ideas below not done.

- Tool: `simple-git-hooks` + `lint-staged` (two dev deps, no `.husky/` dir). Husky works too; pick what lead prefers.
- `pre-commit`: `lint-staged` → `prettier --write` + `eslint --fix` on staged files. Fast, seconds.
- `pre-push`: `pnpm verify`. Plus `pnpm smoke:desktop` when `git diff --name-only @{u}..` touches `apps/desktop/`.
- Escape hatch: `--no-verify`, document in README.
- Other hook ideas: block committing `*.mccb` / `*.pdf` / `*.xlsx` outside `packages/formats/fixtures/` (confidentiality rule already in `.gitignore`, hook catches `git add -f`); check `pnpm-lock.yaml` in sync when `package.json` changed (`pnpm install --frozen-lockfile --offline`).
- Windows: hooks run in Git Bash. Keep scripts as `pnpm` calls, no bash-only syntax.

## P2. Commit `.vscode/` and `.devcontainer/` (lead said OK if useful)

- Already exist locally, untracked: `tasks.json` (all pnpm scripts), `launch.json` (Chrome debug web), devcontainer (node 22, pnpm store volume, eslint/prettier/vitest extensions).
- Add `.vscode/extensions.json` with the same recommendations as the devcontainer.
- Add `launch.json` config for Electron main + renderer debugging. That is the part the lead's projects lack.
- Devcontainer cannot run Electron GUI. Say so in its README line; desktop dev stays on host Windows.

## P3. Test setup for `packages/ui` (before MM-UI-01 / MM-UI-04)

- Add `@testing-library/jest-dom`, `@testing-library/user-event`.
- `vitest.config.ts`: `globals: true`, `setupFiles: ['./src/test/setup.ts']`.
- `src/test/setup.ts`: jest-dom import, force `en` locale once i18n exists.
- `src/test/renderWithProviders.tsx`: Platform (fake), i18n, repositories (in-memory fakes).
- `src/test/fixtures.ts`: `buildRecipe`, `buildCookbook`, `buildCategory`, `buildImage` with `overrides`.
- Domain builders under `packages/domain/src/testing/`, exported for other packages' tests only.
- Rewrite `AppShell.test.tsx` to `toBeInTheDocument` as first example.

## P4. Commit `.claude/launch.json`

- Lead commits it in steam-progress. Menu-manager `.gitignore` ignores whole `.claude/`.
- Change to ignore `.claude/*` but keep `!.claude/launch.json` (and maybe `!.claude/settings.json` for shared permissions). `settings.local.json` stays ignored.
- Draft content in workspace `.claude/launch.json`.

## P5. i18n foundation (MM-UI-04, marked "recommended next task" in M1 plan)

- Port steam-progress `i18n/index.ts` design: bundled resources, sync init, typed keys, per-feature namespaces, `Intl` formatters, forced `en` in tests. See `steam-progress-patterns.md` §4.
- Adds `i18next` + `react-i18next`. Needs lead OK (new deps) or ADR.

## P6. Shared UI states (MM-UI-01)

- `EmptyState`, `ErrorState`, `Skeleton`, `AppErrorBoundary`, notifications (toast) provider. Token-based CSS. See §3.

## P7. CI (MM-SETUP-05, blocked on Q-OPS-1 hosting)

- When hosting known: copy steam-progress `ci.yml` shape. Windows runner, `pnpm verify` + `pnpm smoke:desktop`, upload `apps/web/dist` and `apps/desktop/out`.

## Questions for lead

- Commit message style: menu-manager uses `chore:` / `docs:`, steam-progress uses plain imperative sentences. Which?
- Default branch: rename `master` → `main` (M1 plan says `main`)?
- Branch names: `feature/MM-xxx-topic` (M1 plan) or plain `topic` (steam-progress)?
- OK to add TanStack Query later if storage hooks start repeating invalidation logic?
