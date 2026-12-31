---
name: post-merge
description: After a menu-manager PR merges, clean merged local branches, rebase the active draft PR, retest from its ticket checklist in Chrome, and update the PR and task notes.
---

# Post-merge cleanup

Use for `post-merge` requests, with an optional merged PR and current draft PR:

`post-merge 53060 -> 53094`

## Steps

1. Read `CLAUDE.md`, `menu-manager/CLAUDE.md`, `meta/docs/pull-requests.md` and the current task README.
2. Fetch all remotes with pruning.
3. Use Azure CLI (`az repos pr list`) to inspect completed and active PRs when not given. Consider every active personal draft PR and every completed personal PR whose source branch is still local or whose target merged after the local `master` base.
4. Fast-forward local `master` to `origin/master`.
5. Delete only local branches whose PR is completed, whose remote branch is gone, and whose commits are merged. Inspect all completed personal PRs, not only the most recent. Never delete a branch with an active PR or unpushed work.
6. Process every active personal draft PR. For independent drafts, run one background agent per draft in a separate Git worktree to rebase, resolve, verify, retest and update the matching PR record and task notes. Keep the main worktree available. Do not run multiple agents against the same PR or worktree.
7. Rebase each draft branch onto updated `master`. If it had an intermediate target, retarget the PR to `master` after that target merges.
8. Resolve overlaps by preserving both branches' intended behavior. Run `pnpm verify` in the menu-manager container.
9. Read each draft ticket's existing manual QA steps. Retest in Chrome on the web app by default. Run desktop UI tests only when the change touches desktop-only APIs or the desktop shell.
   - Start the web app before browser QA and record its exact URL and process owner.
   - Verify the exact URL with `curl` from the browser host, not only from inside the container. Do not open the browser until the host check returns a page.
   - A container binding to `0.0.0.0` does not publish a host port. If host `curl` fails, set up and verify port forwarding or a host-side proxy before continuing.
   - Stop the web server and any forwarding process after QA, then verify the listener is gone.
10. Update an Azure work item's existing QA steps only when retest reveals a necessary test change. Never add a standalone post-rebase retest comment or heading. Update each draft PR description with reviewer-facing changes and testing results only.
    - Never include rebase history, commit ancestry or hashes, branch/worktree details, conflict resolution, local URLs or ports, process IDs or owners, container details, AI-chat requests, or other local task-process information.
    - Put operational details in the matching `meta/tmp/<ticket>/README.md` and the final chat report, not in the PR.
    - Keep the PR summary/changelog and testing evidence needed for review, plus known scope gaps.
11. Amend each draft's focused commit, then push with `--force-with-lease`. Do not skip repository hooks.
12. Update every `meta/tmp/<ticket>/README.md` after its draft finishes.
13. For each completed PR whose work item is assigned to the user and all work is done, with no remaining local work on this PC, set the work item to `Resolved` and assign it to QA `Anna Zagornaya <Anna_Zagornaya@Jabil.com>`.
14. Report merged branches removed, every draft PR state, ticket handoffs, manual checks, verification, and remaining uncommitted or unpushed work.

## Trigger shorthand

`post-merge` means: use `az` to inspect all completed and active personal PRs, clean every safe merged local branch, rebase all active personal draft PRs, retest every draft ticket, and update the PR records. Update ticket QA steps only when necessary. Independent drafts run in parallel through separate worktrees. Browser QA is complete only after the exact URL passes a browser-host readiness check. PR updates contain only reviewer-facing changes, testing evidence and scope gaps.

An explicit PR pair still limits the run to that draft:

`post-merge 53060 -> 53094`
