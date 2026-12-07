# Lead's conventions (from steam-progress), mapped onto menu-manager

Source: `meta/steam-progress` (finished, same lead). Gap filler only: use a pattern here only where menu-manager has no convention yet.
Each section: what steam-progress does → what to do in menu-manager.

Priority: current menu-manager (code, config, docs, ADRs) > `lead-answers.md` > this file.
menu-manager is young and its conventions will change. Check it first every time; this file is a snapshot from 2026-10-22.
When menu-manager decides a topic covered here, update or delete that section. Known conflicts at the end.

## 1. Feature folder contents

steam-progress `apps/web/src/features/goals/`:

```
GoalsPage.tsx            top-level view of the feature
GoalsPage.test.tsx       page-level behaviour tests
GoalCard.tsx             parts, one component per file (small helpers may share)
GoalFormDialog.tsx
GoalSuggestions.tsx
useGoals.ts              all data hooks of the feature (queries + mutations)
goalLabels.ts            enum → label maps, ordering constants
```

Other recurring files: `XSkeleton.tsx` (loading shape), `xCache.ts` (cache patch helpers), `xAppearance.tsx`.

Menu-manager:

- Same shape inside `packages/ui/src/features/<feature>/`. No `Page` suffix needed (no pages); name the top view after what it is (`CookbookWorkspace.tsx`, `LibraryPanel.tsx`).
- Add `index.ts` per feature (ADR-0005). steam-progress has none and imports deep; menu-manager forbids that.
- One `useX.ts` per feature holds data hooks. Components never touch storage directly.
- File names: components `PascalCase.tsx`, hooks `useCamel.ts`, helpers `camelCase.ts`. Tests beside, `.test.tsx`.

## 2. Data access

steam-progress:

- `src/api/<resource>.ts`: thin typed wrappers. Only place that calls `fetch`.
- `api/client.ts`: one `apiFetch<T>()` + `ApiError { statusCode, code }`.
- Feature hook wraps it with TanStack Query. Query keys are exported constants (`GOALS_QUERY_KEY = ['goals'] as const`), sub-keys `[...KEY, 'list', sort]`, `[...KEY, 'detail', id]`.
- Mutations invalidate own key plus dependent keys in one `invalidateXQueries()` helper.
- Optimistic updates: cancel in-flight, snapshot cache, patch, roll back on error (`features/games/personalCache.ts`).
- Error text: `errorMessage(error, fallback)` shows server message only for expected (4xx) errors, else localized fallback.

Menu-manager equivalent:

- Storage ports in `packages/storage` play the role of `api/`. Features reach them only through hooks.
- No caching library yet (architecture §8). Hooks over ports first. If invalidation logic starts repeating across features, that is the signal to propose TanStack Query (ADR).
- Expected failures are `Result<T, Issue[]>` with issue codes, not thrown `ApiError`. Map issue code → i18n key in the UI. Never show raw error text.

## 3. UI states

Every data view handles four states explicitly: loading (skeleton, not spinner, for content areas), error (`ErrorState` with retry), empty (`EmptyState` with title, description, optional action), data.

Shared pieces in steam-progress `components/ui/`:

- `EmptyState({ title, description?, icon?, action? })`
- `ErrorState({ title?, message, onRetry? })`, default title from `common` i18n.
- `AppErrorBoundary`: class component at app root. Logs, shows generic localized message plus reload. Never shows the error.
- `NotificationsProvider`: app-wide snackbar. `notifyError` / `notifySuccess`. Mutation hooks call it on failure. Forms show errors inline instead (hook returns error to caller).

Menu-manager: these go in `packages/ui/src/components/` (MM-UI-01) and `app/` (boundary, providers). Build with CSS tokens, not MUI.

## 4. i18n (directly applies to MM-UI-04)

steam-progress `apps/web/src/i18n/`:

- i18next + react-i18next. All locales bundled, `initAsync: false`: first render already in right language.
- One JSON namespace per feature (`locales/en/goals.json`), `common` for shared UI, layout, errors, formatting. Default NS `common`.
- English is source of truth for keys.
- Typed keys: `i18next.d.ts` declares `CustomTypeOptions.resources = typeof resources['en']`. Wrong key = compile error.
- `resources` typed with `satisfies Record<Locale, …>`.
- Locale detection: saved choice in `localStorage` (wrapped in try/catch), else browser language, else `en`. `changeLocale()` persists. `languageChanged` sets `document.documentElement.lang`.
- Formatting in `utils/format.ts` via `Intl` and `currentLocale()`. Never `toFixed` for user-visible numbers.
- Label maps that follow language change: object with getters calling `i18n.t` (`goalLabels.ts` `translatedLabels`).
- Plurals via i18next `_one/_other` (`_few/_many` for Slavic).
- Test setup forces `en` before each test, so assertions use English copy.

Menu-manager: same, under `packages/ui/src/i18n/`. UI locale ≠ recipe content language (`LocalizedText`). Do not mix. Desktop: locale detection runs in renderer the same way.

## 5. Component tests

steam-progress style (`features/goals/GoalsPage.test.tsx`):

- Vitest globals on, `@testing-library/jest-dom` matchers (`toBeInTheDocument`, `toHaveAttribute`, `toHaveTextContent`), `@testing-library/user-event` for interaction.
- `src/test/setup.ts`: jest-dom import + force `en`.
- `src/test/renderWithProviders.tsx`: wraps all app providers with test-safe config (no retries). Returns `render` result plus handles (e.g. `queryClient`).
- `src/test/fixtures.ts`: `buildX(overrides: Partial<X> = {})` builders with realistic defaults. Every test builds data from these.
- Data layer mocked per module: `vi.mock('../../api/goals')`, then `vi.mocked(api).fetchGoals.mockResolvedValue(...)` in `beforeEach` after `vi.clearAllMocks()`.
- Queries by role and accessible name: `getByRole('article', { name: 'Finish Hades' })`, `getByRole('region', { name: 'Active' })`, `within(card)`. Components set `aria-label` / `aria-labelledby` so this works. Doubles as a11y check.
- `data-testid` only for markers with no role (badges).
- Test names: plain behaviour sentences ("keeps completed goals as history and shows expired, paused and cancelled sections").
- Every page test covers loading → data, empty, error with retry.

Menu-manager now: explicit imports, `toBeDefined()`, manual `afterEach(cleanup)`. Gap. See `proposals.md` P3.
Mocking: prefer injecting in-memory fake ports through a provider over `vi.mock` of modules. Ports exist for this.

## 6. E2E

steam-progress `apps/web/e2e/`:

- Playwright, chromium, `webServer: pnpm dev`, `reuseExistingServer: !process.env.CI`, `trace: 'on-first-retry'`.
- `mockApi.ts`: stateful in-memory fake backend via `page.route`. State persists within a test, so flows behave like real ones.
- One spec per feature journey. Asserts on outgoing request bodies (`page.waitForRequest`, `postDataJSON()`), e.g. never sends `userId`.
- No external network in any test (no Steam, no OpenAI).

Menu-manager (architecture §9, M2/M3): no backend to mock. Seed storage instead (fake-indexeddb is node only; in browser seed IndexedDB through a test hook or an import of a sanitised fixture). File dialogs: Playwright `setInputFiles` on web, mocked `Platform` IPC on desktop.

## 7. Backend-style patterns usable in `domain` / `formats`

- Strategy registry: one class per variant, one `Record<Type, Strategy>` in `strategies/index.ts`. Comment: "Adding a type means adding one class and one entry here." Fits per-format adapters and per-oven-model rules.
- Tunables in one `x.config.ts` const object, each number with a one-line JSDoc reason. Fits oven limits, text length caps.
- Test builders in a `testing/` folder next to the module (`goals/testing/goal-builders.ts`), with header "Not part of the application build". Fixed `NOW` constant for dates.
- Error classes carry stable `code` plus translated message. Code is the contract; text changes freely.
- Pure engines, I/O at edges. Engines take a prebuilt context object, return plain data.

## 8. Comments

- Exported functions and non-obvious modules get a JSDoc block saying why or which rule, not what.
- Short inline comments for domain rules and edge cases ("Storage can be unavailable (private mode); fall back to the browser.").
- Reference the source rule or doc where it exists (menu-manager already cites spec sections, keep doing that).

## 9. Git and PRs

- Branch per change, kebab-case topic, no prefix: `i18n-plumbing`, `fix-legacy-time-zone-names`, `phase8-leaderboard`. Menu-manager M1 plan (MM-SETUP-04) proposes `feature/MM-xxx-*` with ticket id. Use that; it carries the ticket.
- Large work split into sequential PRs (`i18n-plumbing` → `i18n-web-strings` → `i18n-api-strings`).
- PR merged with merge commit. Usually one commit per PR.
- Commit subject: imperative plain sentence, says user-visible effect: "Batch achievement writes so large games sync within the transaction timeout". No conventional prefix in steam-progress. Menu-manager history uses `chore:` / `docs:` prefixes. Ask lead which; until then follow menu-manager.

## 10. Docs

- README grows a section per phase/feature: Data model, Architecture, API, Frontend, Tests. Menu-manager equivalent: `docs/design.md` + `architecture.md` + milestone files. Keep updating those per feature, same discipline.
- README "Tests" section lists each spec file and what it proves. Menu-manager lacks this. Candidate: per-milestone test list in `docs/milestones/`.
- `docs/spikes/<phase>-<topic>.md` for technical investigations: executive summary, findings, sanitised sample, security, risks, recommendation, PoC commands, sources. Use for format reverse-engineering (eikon, Cumulocity).
- `docs/production.md` runbook. Menu-manager equivalent arrives at M5 (packaging, signing, hosting).
- `TODO.md` for loose user-reported issues. Menu-manager uses milestones + traceability instead; don't add TODO.md without asking.

## 11. Tooling

- CI: GitHub Actions single `verify` job, `concurrency: ci-${{ github.ref }}` with cancel-in-progress, `pnpm/action-setup` reading `packageManager`, `pnpm install --frozen-lockfile`, then the same scripts as local. Header comment states purpose ("Does not deploy anything").
- `.claude/launch.json` committed with dev server configs (`web`, `web-preview`, `api`). Menu-manager gitignores `.claude/`. See `proposals.md` P4.
- `.env.example` documents every variable. Menu-manager has no env yet; same rule when it does.
- `pnpm-workspace.yaml` `onlyBuiltDependencies` with a comment per entry saying why. Menu-manager needs none today (comment there explains); keep the comment-per-entry rule if one is added.

## Conflicts: menu-manager wins

| Topic | steam-progress | menu-manager |
|---|---|---|
| Feature public API | deep imports | `index.ts` per feature, no deep imports |
| Pages / routing | `XPage.tsx`, React Router | no `pages/`, no router, view modes |
| UI kit | MUI + emotion `sx` | CSS custom properties, `--mc-*` tokens |
| Server state | TanStack Query | storage ports, no cache lib yet |
| Prettier | double quotes, wide lines | single quotes, width 100 |
| Lint | `tsc --noEmit` only | type-aware ESLint |
| TS strictness | `strict` | `strict` + `noUncheckedIndexedAccess`, no `any` |
| React | 18 | 19 (`use()` instead of `useContext`) |
| Default branch | `main` | remote `master`; M1 plan says `main` |
| Branch names | `topic-name` | `feature/MM-xxx-topic` (M1 plan) |
