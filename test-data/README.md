# ProcureAI Test Data — Fusion SaaS

Creates a full **"ProcureAI Test"** dataset in Fusion SaaS (FSCM REST 11.13.18.05) so the
ProcureRite REST migration can be tested end-to-end. Everything created is tagged with the
marker text **`ProcureAI Test`** in names/descriptions, so it's easy to find and clean up.

## What it creates (in dependency order, chaining IDs)
1. **Item** — `PROCUREAI-TEST-ITEM-01` (master org `000`)
2. **Project** — `ProcureAI Test Project` / `PAITEST001`
3. **Purchase Requisition** (1 goods line) → **submit**
4. **Draft Purchase Order** (resolves SupplierId by name) → **submit**
5. **Supplier Negotiation** (CreateNegotiationFromTemplate)
6. **Receipt** (against the created PO)

Payloads are derived from the app's **proven example request bodies** (`services/*/examples/*`),
re-tagged and chained. Stdlib-only (urllib) — no `pip install` needed.

## Run it
```powershell
# 1) DRY RUN first — prints every payload, makes NO calls:
python create_procureai_test_data.py --dry-run

# 2) Real run — set creds in env (never hardcode them):
$env:FUSION_BASE = "https://fa-etao-dev20-saasfademo1.ds-fa.oraclepdemos.com"
$env:FUSION_USER = "<rest-user>"
$env:FUSION_PASS = "<password>"
python create_procureai_test_data.py
```
bash: `FUSION_BASE=... FUSION_USER=... FUSION_PASS=... python create_procureai_test_data.py`

Run a subset: `--only item,project`  •  skip steps: `--skip negotiation,receipt`

## Before a real run — confirm these exist in YOUR instance (edit `CONFIG` in the script)
The transaction steps reference instance-specific values. Defaults come from the dev20 example
payloads (`fa-etao-dev20`); change them in the `CFG` block if your instance differs:
- `project_template` (`SourceTemplateName`), `owning_org_name` (`OwningOrganizationName`)
- `pr_category_name` (`CategoryName`), `supplier_name` + `supplier_site_code`, `buyer_name`
- `requisitioning_bu_id`, `preparer_id`, `requester_id`, `destination_org_id`, `deliver_to_location_id`
- `procurement_bu_name`, `negotiation_template` / `negotiation_style`

The script resolves **SupplierId** (and can resolve ItemId) by name via GET; the other surrogate
IDs are taken from `CFG`. A 4xx on any step is printed and the run continues with the rest, so a
single missing prerequisite won't stop the whole dataset.

## Make it visible in the UI — `seed_plan_visibility.py` (REQUIRED after creating a test project)
A project created directly in Fusion is **not** in the ORDS projects cache
`RITE_PDSC_PJF_PROJECTS_ALL` (that cache is filled by the OIC sync). The plan-lines screen
reads through ORDS and joins plan lines to that cache on `project_id` + gates by BU access, so
**Fusion test projects and their plan lines stay invisible in the UI** until the cache row exists
and `rite_pdsc_plan_details.project_id` is set. Run this once per test project:
```bash
export PDSC_DSN="129.158.228.138:1521/TIMERTPDB"; export PDSC_USER=PDSC; export PDSC_PASS=PDSC
export FUSION_BASE=...; export FUSION_USER=...; export FUSION_PASS=...   # to auto-resolve ProjectId
python seed_plan_visibility.py --project PAITEST001          # or pass --project-id/--org-id to skip Fusion
```
Idempotent; verifies the exact ORDS read returns the line. Requires `oracledb`
(`pip install --user oracledb`); the Fusion lookup is stdlib-only.

## Notes
- **Master data already seeded:** the dev20 demo instance already has Suppliers, Buyers,
  Currencies, UOMs, Categories, etc. This script focuses on a known **test Project + Item** and
  the **transaction chain**; supplier/category creation is intentionally not included (those are
  better set up via the SaaS UI / FBDI and usually already exist).
- **Credentials:** use a current REST user — NOT any exposed/legacy credential. Nothing is
  hardcoded; creds come from env vars.
- **Cleanup:** find test records by the `ProcureAI Test` tag (project name/number, item number
  `PROCUREAI-TEST-ITEM-01`, requisition/PO descriptions).
