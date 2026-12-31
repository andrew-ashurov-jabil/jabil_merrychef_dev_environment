# Meta Documentation Index

**Local knowledge, task references and development resources for Jabil Merrychef workspace.**

Last updated: 2026-11-20

---

## Quick Start

**New to this codebase?** Start here:

1. **[COOKBOOK_QUICK_START.md](COOKBOOK_QUICK_START.md)** (10 min read)
   - What you have: samples, documentation, code status
   - File format basics: eikon vs conneX
   - Development path and key architecture points
   - Running checks and common tasks

2. **[COOKBOOK_CODE_REFERENCE.md](COOKBOOK_CODE_REFERENCE.md)** (reference)
   - Code module structure
   - Reader APIs and type definitions
   - Implementation details and patterns
   - Debugging tips

3. **[COOKBOOK_SAMPLES_GUIDE.md](COOKBOOK_SAMPLES_GUIDE.md)** (reference)
   - What's in each sample cookbook
   - How to load and inspect them
   - Testing strategy
   - What not to do

---

## Project Documentation

**In menu-manager** (the source of truth for code):

| Document | Purpose | Audience |
|----------|---------|----------|
| [docs/data-formats.md](../../menu-manager/docs/data-formats.md) | Full specification of data model, file layouts, conversion rules | Everyone (20 min to understand scope) |
| [docs/eikon-to-connex-mapping.md](../../menu-manager/docs/eikon-to-connex-mapping.md) | Field-by-field conversion proposal (not yet approved) | Implementers of conversion logic |
| [docs/open-questions.md](../../menu-manager/docs/open-questions.md) | Outstanding format and conversion decisions | Decision-makers, implementers |
| [docs/architecture.md](../../menu-manager/docs/architecture.md) | App architecture, package layout, storage | App developers |
| [docs/sources.md](../../menu-manager/docs/sources.md) | Reference material inventory (D3–D15) | Researchers, decision reviewers |
| [docs/decisions/0011-eikon-star-category-tree.md](../../menu-manager/docs/decisions/0011-eikon-star-category-tree.md) | How STAR nested categories become 2-level menus | eikon reader implementers |

---

## Working Notes

**In this folder** (non-binding working research and task tracking):

### Cookbook Format Documentation

| Document | Purpose | Last Updated |
|----------|---------|---------------|
| [eicon/knowledge.md](eicon/knowledge.md) | eikon binary format deep dive, sample analysis, converter notes | 2026-11-18 |
| [eicon/emails.md](eicon/emails.md) | Customer requirements and attachment context | Original emails 2026-10-30 |
| [eicon/Specification CBR V 0.6.pdf](eicon/Specification%20CBR%20V%200.6.pdf) | ELREHA's binary specification (reference, verify against samples) | 2018 |
| [connecx/README.md](connecx/README.md) | conneX reader implementation status and deliverables | 2026-11-13 |
| [connecx/SUMMARY.txt](connecx/SUMMARY.txt) | Quick summary of conneX reader PR | 2026-11-13 |
| [connecx/CHECKLIST.md](connecx/CHECKLIST.md) | Completion checklist for conneX reader | 2026-11-13 |

### Sample Cookbooks

| Location | Format | Use |
|----------|--------|-----|
| [eicon/sample_coockbooks/](eicon/sample_coockbooks/) | eikon `.cbr` | Local testing (3 real cookbooks; never commit) |
| [connecx/samples/](connecx/samples/) | conneX `.mccb` | Local testing (never commit) |
| [connecx/samples/prevous_versions/](connecx/samples/prevous_versions/) | Old `.mccb` format | Backwards compat testing |

**None of these files are committed. Use locally only.**

### Support Materials

| Document | Purpose |
|----------|---------|
| [lead-answers.md](lead-answers.md) | Lead's answers on repo setup, branches, layout |
| [steam-progress-patterns.md](steam-progress-patterns.md) | Legacy patterns; last resort after menu-manager code/docs and lead answers |
| [proposals.md](proposals.md) | Changes proposed to raise with lead or as PRs |
| [pull-requests.md](pull-requests.md) | PR process and message format, with examples |

---

## Task Folders

Working notes per task go in `meta/tmp/<ticket-id>-<slug>/`:

| Ticket | Slug | Purpose |
|--------|------|---------|
| 141157 | `connecx reader` | conneX `.mccb` reader (merged) |
| 141342 | `cbr reader` | eikon raw reader (in progress) |
| 141344 | `cbr-to-domain` | eikon binary → domain mapper (planned) |
| 141328 | `mccb-to-domain` | conneX ZIP → domain mapper (planned) |

Each has a `README.md` with status, scope and decisions.

---

## Key Reference Materials

### Binary Specifications

- **eikon** — `eicon/Specification CBR V 0.6.pdf` (official; verify against samples)
- **conneX** — None in this repo; ask leads for current spec
- **Sample eikon files** — Analysed in `eicon/knowledge.md` §2–3
- **Sample conneX files** — In `connecx/samples/`

### Code References

- **conneX reader** — `menu-manager/packages/formats/src/mccb/` (implemented, merged)
- **eikon raw reader** — `menu-manager/packages/formats/src/cbr/` (in progress, unstaged)
- **Domain types** — `menu-manager/packages/domain/` (not yet complete)
- **Storage** — `menu-manager/packages/storage/` (IndexedDB + OPFS)

### Configuration & Conventions

- **Git** — Root `.gitignore` (keep samples local)
- **Build** — `menu-manager/` (pnpm monorepo)
- **Dev container** — Personal; never mention in commits/PRs
- **Azure Boards** — Read-only; references as hyperlinks (`[ID](URL)`)

---

## Common Tasks

### I want to...

**...understand the data model**
→ Read `menu-manager/docs/data-formats.md` (20 min)

**...implement the eikon reader**
→ Start: `COOKBOOK_QUICK_START.md` → `COOKBOOK_CODE_REFERENCE.md` §eikon reader
→ Test: `COOKBOOK_SAMPLES_GUIDE.md` + load samples locally

**...implement eikon→domain mapping**
→ Read: `menu-manager/docs/data-formats.md` §2 (domain model) and §4.9 (conversion)
→ Verify: `docs/eikon-to-connex-mapping.md` (proposal, not yet approved)

**...implement conneX→domain mapping**
→ Read: `menu-manager/docs/data-formats.md` §2 and §3
→ Check: `COOKBOOK_CODE_REFERENCE.md` §conneX reader (types and API)

**...debug a cookbook reading issue**
→ Check: `COOKBOOK_SAMPLES_GUIDE.md` §debugging
→ Load in gallery: `pnpm --filter @menu-connect/web dev` → port 5173

**...understand STAR categories**
→ Read: `menu-manager/docs/decisions/0011-eikon-star-category-tree.md`
→ Sample: `meta/docs/eicon/sample_coockbooks/menu-Fall-24-25-US-Ver1.cbr`

**...see what's blocked on decisions**
→ Check: `menu-manager/docs/open-questions.md`

**...compare our parsing with Merrychef's converter**
→ Run: `meta/docs/eicon/ConverterSource/` (see `COOKBOOK_SAMPLES_GUIDE.md` §converter)
→ Compare output with `docs/eikon-to-connex-mapping.md`

---

## Working on a Task

### Setup

```bash
# Fork or branch from the ticket
git checkout -b feature/<ticket>-<slug>

# Create task notes (if not already there)
mkdir -p meta/tmp/<ticket>-<slug>
echo "# <Ticket Title>\n\n**Status:** In progress" > meta/tmp/<ticket>-<slug>/README.md
```

### During Work

- Keep `meta/tmp/<ticket>/README.md` updated with status and decisions
- Add findings to task notes (not into menu-manager repo)
- If you answer an open question, note it in `meta/docs/eicon/knowledge.md` or update the proposal
- Use local samples in `meta/docs/eicon/sample_coockbooks/` for testing

### Before Finishing

```bash
# In menu-manager/:
pnpm verify                    # All checks
pnpm --filter @menu-connect/formats test  # Just formats
pnpm smoke:desktop            # Desktop app

# Commit one focused change per PR (if working on PR)
git add <files>
git commit -m "<Ticket> <verb>: <what changed>"

# Never commit:
# - Customer cookbooks
# - Sample artifacts
# - .env contents
# - Temporary converter output
```

### Update Notes After Finishing

- If the work closes an open question, update `docs/open-questions.md`
- If you learned something new, add it to `meta/docs/eicon/knowledge.md`
- Archive task notes and update this index if the task is done

---

## Keeping Knowledge Up To Date

This workspace shares working notes between sessions. Help the next dev:

1. **Answer open questions?** Update `menu-manager/docs/open-questions.md`
2. **Learn new format details?** Add to `meta/docs/eicon/knowledge.md` or `connecx/`
3. **Confirm sample behaviour?** Note in `COOKBOOK_SAMPLES_GUIDE.md` §verification
4. **Code patterns discovered?** Add to `COOKBOOK_CODE_REFERENCE.md`
5. **Task complete?** Archive its README and update this index

**Keep confidential materials (cookies, settings, passwords) out of notes.**

---

## Support & References

### External Systems

- **Azure Boards** — https://dev.azure.com/WelBilt/Merrychef%20eikon/
  - Use `az boards` CLI with `--org https://dev.azure.com/WelBilt --project "Merrychef eikon"`
  - Reference tickets as `[ID](URL)` in PRs and docs
- **Figma design** — https://www.figma.com/design/ygVEyXfcjw6HnqWVedCAwt/
- **FigJam discussion** — https://www.figma.com/board/0q05TxKUlv3dib5JKtyBfT/

### Getting Help

- **Leads** — See `lead-answers.md`
- **Code questions** — Check `menu-manager/CLAUDE.md` and `docs/`
- **Format questions** — Check `docs/data-formats.md` and `docs/open-questions.md`
- **Sample issues** — Inspect locally using `COOKBOOK_SAMPLES_GUIDE.md`

---

## Document Maintenance

| Document | Maintainer | Frequency |
|----------|-----------|-----------|
| This index | AI + devs | As tasks complete |
| COOKBOOK_QUICK_START.md | Devs | When major structure changes |
| COOKBOOK_CODE_REFERENCE.md | Implementers | When reader APIs change |
| COOKBOOK_SAMPLES_GUIDE.md | Testers | When new samples arrive |
| eicon/knowledge.md | Researchers | As binary details confirmed |
| connecx/README.md | PR authors | At PR completion |
| menu-manager/docs/ | Leads | As decisions finalize |
| open-questions.md | Decision-makers | As questions are answered |

---

## Related Configurations

- **menu-manager/** — Main app repo (React + Electron, TypeScript, pnpm)
  - See `menu-manager/CLAUDE.md` and `menu-manager/docs/` for code rules
- **meta/steam-progress/** — Legacy reference implementation (read-only; inspect only as a last resort)
- **Azure tickets** — Single source of truth for scope (read-only via CLI)

---

## At a Glance

```
Workspace Structure
├── menu-manager/                 # App repo (TypeScript, React, Electron)
│   ├── packages/formats/src/     # Readers and writers
│   │   ├── mccb/                 # conneX reader (MERGED)
│   │   └── cbr/                  # eikon reader (IN PROGRESS)
│   └── docs/                     # Specifications, decisions, open questions
│
├── meta/docs/                    # Working notes and research (this folder)
│   ├── eicon/                    # eikon format documentation
│   │   ├── knowledge.md          # Binary structure analysis
│   │   ├── sample_coockbooks/    # Real cookbooks for testing (local only)
│   │   └── Specification*.pdf    # Binary specification reference
│   │
│   ├── connecx/                  # conneX format documentation
│   │   ├── README.md             # Reader implementation status
│   │   └── samples/              # Real packages for testing (local only)
│   │
│   └── COOKBOOK_*.md             # Developer guides (this session)
│       ├── QUICK_START.md        # Start here
│       ├── CODE_REFERENCE.md     # API and type reference
│       └── SAMPLES_GUIDE.md      # Using test cookbooks
│
└── meta/tmp/                     # Per-task working notes (not committed)
    ├── 141157-connecx-reader/    # Merged task
    └── 141342-cbr-reader/        # In-progress task
```

---

## Getting Started Now

1. Read **[COOKBOOK_QUICK_START.md](COOKBOOK_QUICK_START.md)** (10 min)
2. Check your ticket in Azure Boards
3. Create/update `meta/tmp/<ticket>/README.md` with status
4. Use **[COOKBOOK_CODE_REFERENCE.md](COOKBOOK_CODE_REFERENCE.md)** as a reference while coding
5. Use **[COOKBOOK_SAMPLES_GUIDE.md](COOKBOOK_SAMPLES_GUIDE.md)** to test locally
6. Keep this index updated as you discover new things

**Questions?** Check the linked docs, task notes, or ask the leads (see [lead-answers.md](lead-answers.md)).
