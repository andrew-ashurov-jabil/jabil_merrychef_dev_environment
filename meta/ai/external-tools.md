# External tools

## Azure Boards

- Azure Boards: https://dev.azure.com/WelBilt/Merrychef%20eikon/
- Pass `--org https://dev.azure.com/WelBilt` on every `az boards` / `az repos` call. Global az default is another org.
- `work-item show|update` reject `--project`.
- PR commands: `meta/docs/pull-requests.md`.
- Guard nullable fields in `az devops invoke --query` filters before `contains()` or other string functions.
- `complete with rebase` requires a verified explicit rebase-completion path. `az repos pr update` has no merge-strategy option and defaults to `noFastForward`. If the requested strategy cannot be set and verified before completion, stop and give the user the exact action. Never substitute another merge strategy or complete first and rebase a local branch afterward.
- Create, update, comment on, or move work items only when asked. Linking own PR to its ticket is always fine.
- Comment: `az boards work-item update --id <id> --discussion '<html>'`.

## Figma

- Design: https://www.figma.com/design/ygVEyXfcjw6HnqWVedCAwt/Menu-Manager (file key `ygVEyXfcjw6HnqWVedCAwt`).
- To read it, load `.env` here (`set -a; . ./.env; set +a`) and call REST API with header `X-Figma-Token: $FIGMA_TOKEN`. No Dev Mode, no MCP.
- Never print the token. Never copy it into menu-manager.
- Check before UI work. `menu-manager/docs/architecture.md` says no final Figma, so it is a reference, not a spec.

## FigJam

- Board: https://www.figma.com/board/0q05TxKUlv3dib5JKtyBfT/Menu_Manager (file key `0q05TxKUlv3dib5JKtyBfT`).
- Use the same Figma token.
- Source the Figma design was copied from. Also holds designer and customer discussion.
- To find why a design looks the way it does or what the customer asked, search it. Discussion sits in sticky and text nodes, not in the comments API.
