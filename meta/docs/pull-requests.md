# Pull requests

## Process

- One focused commit per PR where possible: `<type>(<scope>): <summary> for MM-<ticket>`.
- Until review starts, fold changes in with `git commit --amend` and `git push --force-with-lease`.
- Open as draft: `az repos pr create --org https://dev.azure.com/WelBilt --project "Merrychef eikon" --repository menu-manager --source-branch <branch> --target-branch master --draft true`.
- Always link the work item: `az repos pr work-item add --id <pr> --work-items <ticket> --org https://dev.azure.com/WelBilt`.
- Publish (`az repos pr update --id <pr> --draft false`) once the acceptance criteria are met or their gaps are listed under `### Missing`.

## Message

Examples: [52268](https://dev.azure.com/WelBilt/Merrychef%20eikon/_git/menu-manager/pullrequest/52268), [52296](https://dev.azure.com/WelBilt/Merrychef%20eikon/_git/menu-manager/pullrequest/52296), [52862](https://dev.azure.com/WelBilt/Merrychef%20eikon/_git/menu-manager/pullrequest/52862) (ticket quoted).

- Short conventional title, same as the commit: `feat(formats): read .cbr cookbook files for MM-141342`.
- Start with `Work item:` and the ticket hyperlink.
- `## Summary`: short bullets for the changes, scope limits and important known issues.
  - Ticket with a detailed description or acceptance criteria: quote each requirement and criterion verbatim with `>` (blank line between quotes). Under each, say briefly what was done, with method names and issue codes. End with `### Added` (beyond the ticket) and `### Missing` (not done, with the ticket that covers it).
  - Otherwise: mark each change **Added**, **Extended**, **Changed** or **Updated** and name the file or symbol, so reviewers can trace it in the diff. List what was left unchanged on purpose.
- `## Testing`: checks actually run and their results. Include manual samples only when checked.
- Azure caps the description at 4000 characters. Check the length before `az repos pr create|update`.
