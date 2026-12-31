# Task workflow

## Working notes

`meta/tmp/` is the shared scratchpad for in-progress tasks and research results; both the user and AI use it. Not in any repo.

- One folder per task: `meta/tmp/<ticket-id>-<slug>/` (example: `meta/tmp/140152-ui-controls/`). Use the MM/Azure work item id when there is one.
- Inside: `README.md` (status, scope, decisions, open questions), numbered notes (`01-topic.md`), and `assets/` or `img/` for files.
- If a task has a ticket id, check only its matching folder and read its `README.md`. Without a ticket id, do not scan all task folders. Keep relevant notes updated as work progresses.
- Put research results, Figma/Azure findings and drafts here, not in the workspace root and not in `menu-manager/` unless the task targets it.
- Never store secrets or the `FIGMA_TOKEN` in notes.
- Do not delete or rewrite the user's notes; append or add new files.

## Steps

The user drives each step with a short prompt (in brackets). Without a prompt, stop after Build and report.

1. **Start** ("start work in <ticket>"): read the ticket, its parent and the parent's other children (what they already cover). Check whether the task needs the current branch's unmerged work; if not, branch `feature/<ticket>-<slug>` off updated `master`. Create `meta/tmp/<ticket>-<slug>/README.md` with the ticket text quoted.
2. **Plan**: split the ticket into its requirements and acceptance criteria, quoted verbatim. Map each to `docs/` (US-, Q-, traceability row). List gaps: what the milestone needs but the ticket misses, and what other tickets cover. Ask all design questions at once, each with a recommended default. Record the answers in the README.
3. **Build**: follow the code rules. Tests for each requirement and each refused case. Update `docs/` and the traceability matrix. `pnpm verify`.
4. **Review** ("review my branch"): only `master...HEAD`. Findings ranked **Worth fixing**, **Low**, **Nits**, with file links. No edits until asked; "fix <group>" fixes that group only.
5. **Check** ("is everything done?"): quote each requirement and criterion verbatim, name the symbol and test that cover it, and state each gap plainly.
6. **Ticket** ("comment in ticket"): short HTML comment, usually what the PR added beyond the ticket.
7. **PR** ("do PR", "publish"): read and follow `meta/docs/pull-requests.md` (commit, draft, work item link, message, publish).
8. **Notes**: update the task README after each step. Change workspace `.md` files only when asked.

End every step's report by naming uncommitted or unpushed work. Beyond the ticket: ask first. If added, list it under the PR's `### Added` and offer a ticket comment; otherwise note it as follow-up in the README.
