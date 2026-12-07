---
name: ui-feature
description: Scaffold or extend a feature folder in menu-manager packages/ui following ADR-0005 and the lead's steam-progress conventions. Use when adding a new UI feature, view, or feature hook in menu-manager.
---

# New UI feature in menu-manager

Read first: `menu-manager/docs/decisions/0005-ui-package-by-feature.md` and existing features in `menu-manager/packages/ui/src/features/`. Copy their shape when they exist. Use `meta/docs/steam-progress-patterns.md` §1–5 only for what menu-manager does not show yet.

## Steps

1. Pick feature folder from ADR-0005 list (`library`, `cookbooks`, `categories`, `recipes`, `images`, `import-export`). New name needs lead OK.
2. Create files flat in `packages/ui/src/features/<feature>/`:
   - `<View>.tsx` top view, `<Part>.tsx` per part.
   - `use<Feature>.ts`: data hooks over storage ports. Components never import `@menu-connect/storage` adapters directly.
   - `<feature>Labels.ts` when enums need UI text.
   - `index.ts`: export only what other features or `app/` use.
3. Every data view renders loading (skeleton), error (`ErrorState` + retry), empty (`EmptyState`), data.
4. All text through i18n, namespace = feature name. No hard-coded strings once MM-UI-04 lands.
5. Accessible names on landmarks and repeated items (`aria-label`, `aria-labelledby`) so tests query by role.
6. Business rules go to `packages/domain`, not the feature.
7. Tests beside code: `<View>.test.tsx`. Data from fixture builders. Fake ports through providers. Cover loading, empty, error, main interactions with `user-event`.
8. Shared component? Move to `components/` only when a second feature needs it.
9. Run `pnpm verify` in `menu-manager/`. Update `docs/requirements-traceability.md` status for the MM- ticket.
