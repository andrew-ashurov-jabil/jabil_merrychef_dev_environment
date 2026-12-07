# Lead answers (onboarding, 2026-10)

Questions asked after first build of menu-manager. Answers from lead.

| # | Question | Answer | Status in repo |
|---|---|---|---|
| 1 | Commit `.vscode`, `.devcontainer`? Or `.gitignore` them? | Commit when useful. Lead has nothing to share yet. | `.vscode/` and `.devcontainer/` exist locally, untracked. Candidate PR. |
| 2 | Pre-commit hooks (format, lint, tests)? | Yes, especially without CI/CD. Things like `pnpm verify`, `pnpm smoke:desktop`. | Set up with Husky: pre-commit runs `npm test`; pre-push runs `pnpm verify`. `pnpm smoke:desktop` remains manual after desktop changes. |
| 3 | Releases: tags or release branches? | Neither. Occasional demos. Small team: main + feature branches. | Remote default is `master`; M1 plan (MM-SETUP-04) says `main` + `feature/MM-xxx-*`. Ask before renaming. |
| 4 | UI directory layout? | Package-by-feature in `packages/ui`. Shared primitives in `components/`. One folder per feature. No `pages/`. Lead adds examples. | Recorded as ADR-0005. |
| 5 | Reference repo with conventions? | Yes, access on GitHub username. Electron project differs, lead adds more examples. | Got `steam-progress`. Patterns in `steam-progress-patterns.md`. |

## Follow-ups

- Send GitHub username to lead.
- Watch menu-manager for lead's example features. Update `steam-progress-patterns.md` where they differ.
