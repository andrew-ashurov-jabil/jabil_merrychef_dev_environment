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

## Private regression smoke

1. Before editing, outline the app parts the change can affect in `meta/tmp/<ticket>-<slug>/README.md`. Focus on affected UI views, flows and nearby shared UI because module behavior already has automated coverage; include non-UI surfaces only when the change can affect them.
2. Before editing, run the smallest repeatable smoke test for those parts and record the existing behavior locally. Include representative interactions plus visible checks for layout, spacing and text presentation.
3. After implementation, rerun the same smoke test and compare it with the baseline. Use the most efficient reliable evidence for the UI: screenshots and visual diff by default, plus DOM measurements or Playwright assertions when they reveal layout issues better. Review every difference in affected and adjacent UI. Small fixes and improvements are allowed in the affected UI, including padding, clipping, spacing, alignment and text presentation. Keep unrelated UI unchanged unless a modified shared component makes the impact unavoidable. Treat unrelated or unintended differences as regressions.
4. Keep the affected-area outline, baseline, evidence and comparison private under `meta/tmp/<ticket>-<slug>/`. Never put them in repository files, commits, PR descriptions, PR comments, ticket fields or ticket comments. Treat this as personal regression memory, not public manual QA.

## Manual QA

1. Derive reproducible QA steps from the ticket and implemented behavior. Cover every requirement and acceptance criterion; include the expected result, refused cases, persistence/reload, and the real browser flow.
   - A "Step" name is not enough. Under **Steps**, give the ordered actions a QA tester can perform without implementation knowledge.
   - State the required starting state, sample file or UI state, exact field/value to change, buttons to press, and observation to make.
   - When a scenario needs a modified cookbook, include file-copy, archive-edit, identity-preservation, recipe/menu changes and re-pack steps. Do not assume QA has an unseen synthetic fixture.
   - When a test needs a generated cookbook, converted file, fixture, image, browser state file, or other sample data, create it under `meta/tmp/<ticket>-<slug>/manual-qa-fixtures/`. Keep generated QA files outside the repository; never commit, link from application code or mention workspace-local paths in the ticket or PR. Quote only the file name where a QA tester needs it.
   - Minimize fixture count. First read the cookbook catalog next to the sample files in `meta/docs/connex/` and `meta/docs/eicon/`, and use a fitting local file before generating anything. Reuse files from the ticket's other scenarios next. Generate a cookbook only after those sources cannot satisfy the required setup. Prefer one fixture for multiple compatible scenarios.
   - Keep a README catalog in each cookbook sample folder. For each file, record format, model/layout, recipe count, language, notable values, expected validation/import issues, and useful QA scenarios. Add or update its entry after a sample is inspected; do not rescan binary files unless the catalog is missing or stale.
   - Add a README in the fixture folder. Name every file, its scenario, required starting state, relevant values and expected result. For a derived fixture, name the existing source sample. Do not copy real customer files or secrets into the repository.
   - Review every scenario for hidden setup or data dependencies. Make prerequisite scenarios explicit or repeat the required setup.
2. Test the changes in Chrome on the web app by default. Use headless automation when appropriate.
   - Track every dev server, port forwarder, browser helper or desktop process started for QA.
   - Stop only those QA processes before reporting back, using their exact process/container IDs. Never assume VS Code, the container or browser closure stopped them.
   - Verify each temporary port or process is closed after QA. Do not leave a QA server running unless the user explicitly asks.
3. Test desktop UI only when the change touches desktop-only APIs or desktop behavior. Do not run desktop UI checks for shared web/renderer-only work.
4. Add a concise HTML manual QA comment to the ticket with `az boards work-item update --discussion`. Use one numbered `<h3>` heading per scenario, then **Steps** as an ordered list and **Expected** as a bullet list. Keep each step to one short action or a tightly related action group. Do not include test results, implementation notes, automated checks, PR links, branch names, local paths, environment details, or development/debugging notes.
   - Format:
     - `<h3>1. Scenario name</h3>`
     - `<p><strong>Steps</strong></p><ol><li>...</li></ol>`
     - `<p><strong>Expected</strong></p><ul><li>...</li></ul>`
   - Attach a generated fixture to the ticket only when the user asks after manual testing.
   - Name files from `meta/docs/` directly. Name custom files in the ticket only after they are attached, and link each filename to its attachment.
   - Upload binaries with the Azure DevOps attachment REST API, not `az devops invoke`, which decodes `--in-file` as text.
   - Get the Azure DevOps AAD token for resource `499b84ac-1321-427f-aa17-267ca6975798` and tenant `4a19e954-f486-462a-b4cc-256ed3b9c077`. Encode `:<token>` as Base64 and send it as `Authorization: Basic <base64>`. Never print or persist the token.
   - POST each file as `application/octet-stream` to `https://dev.azure.com/WelBilt/Merrychef%20eikon/_apis/wit/attachments?fileName=<name>&api-version=7.1-preview.3`, then PATCH the work item with an `AttachedFile` relation for each returned URL.
   - Keep attachments optional. The QA step must remain reproducible without the attachment when practical.
   - In the relevant scenario's **Steps** list, offer the attachment as a short alternative such as `(or use attached <filename>)`. If the custom file is not attached, give the setup steps without naming it.
   - Never replace the exact required values or fixture-building actions with an attachment-only instruction.
   - Attach only the files needed for that scenario; record the filenames and ticket attachment result in `meta/tmp/<ticket>-<slug>/README.md`.
5. Update the draft PR description with the implementation, testing, and any `### Missing` work.
6. Amend and push the focused PR commit with force-with-lease. Do not skip hooks.
7. Update `meta/tmp/<ticket>-<slug>/README.md`.

## Trigger shorthand

`start-next` selects and builds one best-fit uncompleted ticket assigned to the user.

`start-next <ticket>` skips ranking and builds that ticket if it is assigned to the user and unblocked.
