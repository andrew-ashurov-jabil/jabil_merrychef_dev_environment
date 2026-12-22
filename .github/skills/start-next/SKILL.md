---
name: start-next
description: Select the best next Azure Boards ticket assigned to the user, activate it, implement it, open and link a draft PR, add manual QA steps, and test the changes.
---

# Start next ticket

Use for `start-next` with no ticket, or `start-next <ticket>` to force one ticket.

## Selection

1. Read `CLAUDE.md`, `menu-manager/CLAUDE.md`, `meta/docs/pull-requests.md`, the relevant milestone plan and current traceability.
2. Use Azure CLI (`az boards query`) to inspect every assigned, uncompleted work item.
3. Prefer the earliest active milestone. Rank by:
   - explicit dependency order and task-list target date
   - unblocked prerequisites already merged
   - continuation of the current feature or draft PR
   - smallest clear, reviewable scope
   - board state and stack rank
4. Exclude closed/resolved work, work with an active PR owned by the user, blocked work, and tickets assigned to another person.
5. With no explicit ticket, select the highest-ranked ticket and report why. Do not ask unless selection is genuinely tied or scope is missing.
6. Before code, read the selected ticket, parent, and the parent's other children. Detect overlap with active PRs and assigned work.

## Start

1. Move the selected work item to `Active` with Azure CLI (`az boards work-item update --id <id>`). Do this only after the branch and scope are clear.
2. Fetch `origin/master`. Branch from updated `master` unless the ticket depends on an unmerged branch; name it `feature/<ticket>-<slug>` or a matching existing convention.
3. Create `meta/tmp/<ticket>-<slug>/README.md` with the ticket and acceptance criteria quoted verbatim.
4. Create an initial focused commit, push the branch, open a draft PR with `az repos pr create --draft true`, and link the work item with `az repos pr work-item add`.
5. Keep work in that one ticket's scope. Ask before beyond-ticket features.

## Implement

1. Follow `menu-manager/CLAUDE.md`, relevant ADRs, current feature conventions, and the `ui-feature` skill for UI work.
2. Reuse domain, storage and UI patterns before adding abstractions.
3. Add focused tests for every implemented requirement and expected refusal.
4. Update traceability and directly related docs.
5. Run `pnpm verify` in the menu-manager container. Run desktop smoke only when `apps/desktop` changed or a desktop-only API is required.

## Manual QA

1. Derive reproducible QA steps from the ticket and implemented behavior. Cover every requirement and acceptance criterion; include the expected result, refused cases, persistence/reload, and the real browser flow.
   - A "Step" name is not enough. In that cell, give the ordered actions a QA tester can perform without implementation knowledge.
   - State the required starting state, sample file or UI state, exact field/value to change, buttons to press, and observation to make.
   - When a scenario needs a modified cookbook, include file-copy, archive-edit, identity-preservation, recipe/menu changes and re-pack steps. Do not assume QA has an unseen synthetic fixture.
   - Review every row for hidden setup or data dependencies; make prerequisite rows explicit or repeat the required setup in the row.
2. Test the changes in Chrome on the web app by default. Use headless automation when appropriate.
3. Test desktop UI only when the change touches desktop-only APIs or desktop behavior. Do not run desktop UI checks for shared web/renderer-only work.
4. Add an HTML table of manual QA steps and expected results to the ticket with `az boards work-item update --discussion`. Do not include test results, implementation notes, automated checks, PR links, branch names, local paths, environment details, or development/debugging notes.
5. Update the draft PR description with the implementation, testing, and any `### Missing` work.
6. Amend and push the focused PR commit with force-with-lease. Do not skip hooks.
7. Update `meta/tmp/<ticket>-<slug>/README.md`.

## Trigger shorthand

`start-next` selects and builds one best-fit uncompleted ticket assigned to the user.

`start-next <ticket>` skips ranking and builds that ticket if it is assigned to the user and unblocked.
