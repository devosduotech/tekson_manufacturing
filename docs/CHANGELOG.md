# MES Changelog

**Document Type:** Implementation History  
**Version:** 1.0  
**Date:** 2026-08-01  
**Status:** Active  
**Project:** Tekson Manufacturing MES  

---

## v15.1.42 — Configurable Parallel Job Cards

- Start, Resume, and saves that activate or move Job Cards now enforce the
  Workstation's **Job Capacity** (`production_capacity`). Capacity `1` keeps
  the previous behavior; higher values allow that many active Job Cards.
- Each active Job Card uses one slot, regardless of how many time logs or
  employees it has. Queued cards do not use slots. Existing transaction
  locking prevents concurrent requests from taking the same last slot.
- No new migration or asset rebuild is needed when upgrading from v15.1.41.
  Restart the bench after pulling the Python changes.
- All 16 focused tests passed on both ERPNext/Frappe v15 stacks
  (15.124.1/15.124.0 and 15.127.0/15.128.0) and on v16 (16.62.0/16.62.2).
  The change was also confirmed in the testing environment before promotion
  to `main`. Production was not updated.

## v15.1.41 — Single Active Job Card per Workstation

- Enforce workstation availability server-side on Job Card Start, Resume, and
  ordinary saves that activate or move an active draft card.
- Detect unfinished actual time logs without requiring employee allocation;
  ignore production capacity for this rule.
- Serialize timer starts with a transaction-scoped Workstation lock and reject
  stale or duplicate starts. No historical data is rewritten.
- Run `bench --site <site> migrate` before serving the new code to install the
  Job Card workstation index. See [release notes](V15.1.41_RELEASE_NOTES.md).

## Version 1.0.0 - Design Baseline

**Date:** 2026-08-01  
**Status:** Frozen  
**Type:** Design Baseline Release

### Overview

Complete design and architecture documentation for Phase 1 MES implementation.

### Documents Included

**Business Specifications (3):**
- MES_BUSINESS_RULES.md (85 rules)
- MES_EXCEPTION_HANDLING_RULES.md (46 scenarios)
- MES_SECURITY_MATRIX.md (10 roles, 75 permissions)

**Architecture & Design (5):**
- MES_ARCHITECTURE_IMPLEMENTATION.md
- WAREHOUSE_ARCHITECTURE_DECISION.md
- MES_STATE_MACHINE.md
- MES_EVENT_FLOW.md
- MES_SEQUENCE_DIAGRAMS.md

**Technical Specifications (5):**
- MES_DATA_DICTIONARY.md (27 custom fields)
- MES_SERVICE_INTERFACES.md (35 methods)
- MES_REPOSITORY_INTERFACES.md (4 repositories)
- MES_CONFIGURATION_MATRIX.md (40 settings)
- MES_LOGGING_STANDARD.md (7 categories)

**Implementation Planning (6):**
- MES_IMPLEMENTATION_MATRIX.md (10 sprints)
- MES_BUSINESS_RULE_CROSS_REFERENCE.md
- CODE_REVIEW_STANDARDS.md
- MES_PERFORMANCE_BUDGET.md (25+ targets)
- MES_MIGRATION_STRATEGY.md (5 phases)
- MES_TEST_SCENARIOS.md (40+ test cases)

**Project Status (3):**
- PROJECT_TIMELINE.md
- PHASE1_STATUS_REPORT.md
- MES_DESIGN_FREEZE_CHECKLIST.md

---

## Version 1.0.1 - Material Readiness Framework

**Date:** 2026-08-01  
**Status:** Complete  
**Type:** Implementation Milestone

### Sprint 1: Material Readiness Engine

**Business Rules Implemented:**
- MR-010: Stores to Production handoff
- MR-011: Cumulative availability check

**Code Delivered:**
- `tekson_manufacturing/readiness/material_readiness.py` (~1,500 lines)
- `tekson_manufacturing/services/stock_service.py` (~350 lines)
- `tekson_manufacturing/repositories/` (~1,200 lines, 4 repositories)
- `tekson_manufacturing/utils/exceptions.py` (~80 lines)
- `tekson_manufacturing/utils/__init__.py` (~200 lines)

**APIs Delivered:**
- `evaluate_material_readiness(work_order)`
- `can_job_card_start(job_card)`
- `get_transfer_suggestions(work_order)`
- `create_material_transfer_stock_entry(work_order)`

**Tests Delivered:**
- 11 unit tests in `test_material_readiness.py`
- Coverage: 100% of implemented code

**Documentation Delivered:**
- 11 technical specification documents
- Repository interfaces
- Service interfaces
- Data dictionary

---

## Version 1.0.2 - Sprint 2 Complete

**Date:** 2026-08-01  
**Status:** Complete  
**Type:** Implementation Milestone

### Sprint 2: Dependency Engine

**Implemented:**
- DV-001: Previous operation validation
- DV-002: Sequence validation

**Code:**
- `tekson_manufacturing/validation/dependency_engine.py` (800 lines)

**APIs:**
- `validate_previous_operation(job_card)`
- `validate_sequence(work_order)`
- `get_dependency_status(job_card)`
- `can_job_card_start(job_card)`

**Tests:**
- 11 unit tests in `test_dependency_engine.py`

**Integration:**
- Integrated with Sprint 1 (Material Readiness)
- Integrated with Execution Engine

---

## Version 1.0.3 - Sprint 3 Complete

**Date:** 2026-08-01  
**Status:** Complete  
**Type:** Implementation Milestone

### Sprint 3: Execution Engine

**Implemented:**
- JC-001: Job Card Start Permission
- JC-002: Job Card Completion Permission
- JC-003: Job Card Material Check
- JC-004: Job Card Auto-Refresh
- JC-005: Job Card Work Order Link
- WO-001: Auto-Completion Trigger
- WO-002: Duplicate Stock Entry Prevention

**Code:**
- `tekson_manufacturing/execution/execution_engine.py` (900 lines)

**APIs:**
- `can_start_job_card(job_card)`
- `can_complete_job_card(job_card)`
- `complete_work_order_api(work_order)`
- `refresh_job_card_status_api(job_card)`

**Tests:**
- 11 unit tests in `test_execution_engine.py`

**Integration:**
- Integrated with Sprint 1 (Material Readiness)
- Integrated with Sprint 2 (Dependency)
- Full core manufacturing flow complete

---

## Version 1.0.4 - Documentation Governance

**Date:** 2026-08-01  
**Status:** Complete  
**Type:** Documentation Update

### Added Documents

**Governance:**
- DOCUMENTATION_GOVERNANCE.md (baseline control policy)

**Tracking:**
- TECHNICAL_DEBT.md (7 items)
- KNOWN_LIMITATIONS.md (8 limitations)
- MES_INTEGRATION_MATRIX.md (integration tracking)
- CHANGELOG.md (this document)
- DECISION_LOG.md (design decisions)
- RELEASE_CHECKLIST.md (deployment checklist)
- VERSION_ROADMAP.md (version planning)

### Updated Documents

**PHASE1_STATUS_REPORT.md:**
- Realistic metrics (35% by effort, 13% by business rules)
- Executive dashboard
- Production readiness definition
- Integration status

**MES_IMPLEMENTATION_MATRIX.md:**
- Sprint completion summary
- Business rule implementation status
- Progress tracking with burndown charts

---

## Released Versions

### Version v15.1.5 - Customer UAT Release

**Date:** 2026-08-18
**Status:** ✅ Customer UAT Ready
**Branch:** `v15.1.5-uat` / Tag `v15.1.5`

Consolidates Phase 1 (MES Execution) + Phase 1.1 (Planning) with 12 critical bug fixes identified during internal testing.

**Critical Fixes:**
1. Department transfers trigger JC refresh (`purpose` field fix)
2. `custom_start_status` synced with readiness engine
3. Removed broken JS reference (Status column disappearing)
4. `complete_job_card` triggers downstream JC refresh
5. Refresh ALL parallel JCs (not just one)
6. JC status fields reflect lifecycle state (Open/WIP/Completed)
7. `validate_job_card_start` is single source of truth for `can_start`
8. WO status updates on Manufacture SE submit
9. Exploded multi-level BOM (memoization) for material requests
10. Proper SE insert + SLE verification (no silent stock failures)
11. Material readiness skips sub-assemblies (handled by child WO check)
12. `refresh_job_card_status` single evaluation (consistent with auto-update)

See `docs/V15.1.5_RELEASE_NOTES.md` for full details.

---

### Version 1.0.5 - Sprint 4 Complete

**Date:** 2026-08-01  
**Sprint:** 4  
**Focus:** Diagnostics & Messages  
**Business Rules:** DM-001 to DM-004  
**Status:** ✅ Complete

### Code Delivered

**New Modules:**
- `diagnostics/messages.py` (~650 lines)
  - `DiagnosticMessages` class
  - `DiagnosticCategory` enum (8 categories)
  - `SeverityLevel` enum (5 levels)
  - Message builders (6 types)
  - UI formatting methods
  - Context-aware messaging
  - Diagnostic logging

**APIs Delivered:**
- `get_diagnostic_message()` - Build diagnostic messages
- `format_diagnostics_for_ui()` - Format for UI display
- `log_diagnostic_message()` - Log diagnostics

**Tests Delivered:**
- `test_diagnostics.py` (11 tests)
  - DM-001 tests (4 tests)
  - DM-002 tests (6 tests)
  - DM-003 tests (6 tests)
  - DM-004 tests (5 tests)
  - Integration tests

### Business Rules Delivered

- ✅ DM-001: Clear Operator Messages (6 message types)
- ✅ DM-002: Diagnostic Categories (8 categories)
- ✅ DM-003: Severity Levels (5 levels)
- ✅ DM-004: UI-Friendly Formatting (color coding, context)

---

## Planned Versions

### Version 1.0.6 - Sprint 5 Complete

**Date:** 2026-08-01  
**Sprint:** 5  
**Focus:** Department Transfer Integration  
**Business Rules:** WH-001 to WH-005  
**Status:** ✅ Complete

### Code Delivered

**Enhanced Modules:**
- `services/stock_service.py` (~250 lines added)
  - `create_department_transfer()` - WH-004
  - `validate_department_transfer()` - WH-003
  - `is_department_warehouse()` - WH-001
  - `get_department_warehouse()` - WH-002
  - Department mapping (6 Teksons departments)

**APIs Delivered:**
- `create_department_transfer()` - Create inter-department transfers
- `validate_department_transfer()` - Validate transfer parameters

**Tests Delivered:**
- `test_department_transfer.py` (11 tests)
  - WH-001: Warehouse classification
  - WH-002: Department mapping (5 tests)
  - WH-003: Validation tests (2 tests)
  - WH-004: Transfer creation tests
  - WH-005: Naming convention tests

### Business Rules Delivered

- ✅ WH-001: Warehouse Type Classification
- ✅ WH-002: Department-to-Warehouse Mapping
- ✅ WH-003: Department Warehouse Validation
- ✅ WH-004: Department Transfer Creation
- ✅ WH-005: Teksons Naming Convention

---

### Version 1.0.7 - Sprint 6 Complete

**Date:** 2026-08-01  
**Sprint:** 6  
**Focus:** Exception Handling Integration  
**Business Rules:** 46 scenarios (EX-*)  
**Status:** ✅ Complete

### Code Delivered

**New Modules:**
- `diagnostics/exception_handler.py` (~650 lines)
  - Exception hierarchy (6 categories)
  - ExceptionHandler class
  - User-friendly message mapping
  - Context preservation
  - Logging integration
  - 6 convenience raise functions

**Exception Categories:**
- MaterialException (EX-MAT-001 to EX-MAT-008) - 8 scenarios
- ProductionException (EX-PROD-001 to EX-PROD-010) - 10 scenarios
- EquipmentException (EX-EQ-001 to EX-EQ-008) - 8 scenarios
- QualityException (EX-Q-001 to EX-Q-008) - 8 scenarios
- CancellationException (EX-CANCEL-001 to EX-CANCEL-006) - 6 scenarios
- SystemException (EX-SYS-001 to EX-SYS-006) - 6 scenarios

**APIs Delivered:**
- `handle_exception()` - Central exception handling

**Tests Delivered:**
- `test_exception_handling.py` (20 tests)
  - Category classification tests
  - Material exception tests (3)
  - Production exception tests (3)
  - Equipment exception tests (2)
  - Quality exception tests (2)
  - Cancellation exception tests (2)
  - System exception tests (1)
  - Exception handling tests (3)
  - Whitelisted method tests (3)

### Business Rules Delivered

- ✅ EX-MAT-* (8): Material exceptions
- ✅ EX-PROD-* (10): Production exceptions
- ✅ EX-EQ-* (8): Equipment exceptions
- ✅ EX-Q-* (8): Quality exceptions
- ✅ EX-CANCEL-* (6): Cancellation exceptions
- ✅ EX-SYS-* (6): System exceptions

### Version 1.0.8 - Sprint 7 Complete (Planned)

**Sprint:** 7  
**Focus:** Security & Permissions  
**Business Rules:** SEC-001 to SEC-005  
**Expected Date:** Week 6-7

### Version 1.0.9 - Sprints 8-9 Complete (Planned)

**Sprints:** 8-9  
**Focus:** MES UI  
**Expected Date:** Week 7-8

### Version 1.0.10 - Sprint 10 Complete (Planned)

**Sprint:** 10  
**Focus:** Integration Testing & UAT Prep  
**Expected Date:** Week 9  
**Milestone:** Production Ready

### Version 1.1.0 - Phase 1 Release (Planned)

**Focus:** Phase 1 Production Release  
**Milestone:** Customer Go-Live  
**Expected Date:** After successful UAT

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-08-01 | Development | Design baseline frozen |
| 1.0.1 | 2026-08-01 | Development | Sprint 1 complete |
| 1.0.2 | 2026-08-01 | Development | Sprint 2 complete |
| 1.0.3 | 2026-08-01 | Development | Sprint 3 complete |
| 1.0.4 | 2026-08-01 | Development | Documentation governance |
| 15.1.25 | 2026-09-12 | Development | MR qty double-counting fix |
| 15.1.26 | 2026-09-12 | Development | Source warehouse contains match fix |
| 15.1.27 | 2026-10-07 | Development | Work Order warehouse auto-set (WIP/FG/Source) |
| 15.1.28 | 2026-10-07 | Development | Work Order Scrap Warehouse auto-copied from WIP Warehouse |
| 15.1.29 | 2026-10-08 | Development | Raw Material Loss % (RM Loss %) on BOM Item for Material Request generation |
| 15.1.32 | 2026-10-21 | Development | Job Card slowness overhaul (readiness, batching, queued refresh) + Work Order cancel revert |
| 15.1.33 | 2026-10-21 | Development | Job Card dependency lookup includes draft JCs (docstatus != 2); start-blocked message fix |
| 15.1.34 | 2026-10-21 | Development | Allow Line Supervisor + Machine Operator roles for MES execution (JC complete / WO submit) |
| 15.1.35 | 2026-10-23 | Development | Role-model alignment: JC vs WO-release gates; workspace / pick list / BOM Bulk Creator audiences |
| 15.1.36 | 2026-10-26 | Development | Daily Material Planning MR qty: aggregate requirements across the day, deduct WIP stock once |
| 15.1.37 | 2026-10-26 | Development | Operation-driven transfer target warehouse (never the WO header / first-operation WIP) |
| 15.1.38 | 2026-10-27 | Development | Case/whitespace-insensitive operation matching (UAT "could not be resolved" skips) |
| 15.1.39 | 2026-10-27 | Development | Skip warnings name the broken configuration link; Job Card workstation fallback; tolerant WIP warehouse naming |

---

## Version 15.1.27 — Work Order Warehouse Auto-Set

**Date:** 2026-10-07  
**Status:** Released  
**Type:** Feature

### Changes
- Work Order warehouses auto-populated on creation via `before_insert` hook
- FG Warehouse from BOM's `target_fg_warehouse`
- WIP Warehouse from first operation's workstation → plant floor → department WIP
- Source Warehouse defaults to "Stores - TPL"

### Files Changed
- `tekson_manufacturing/services/work_order_service.py` — `set_warehouses()`
- `tekson_manufacturing/hooks.py` — Work Order `before_insert` event

---

## Version 15.1.28 — Work Order Scrap Warehouse Auto-Copy

**Date:** 2026-10-07  
**Status:** Released  
**Type:** Feature

### Changes
- Scrap Warehouse automatically set to WIP Warehouse during Work Order insertion
- Overrides any form default (e.g., "Scrap Stores - TPL") on save
- No synchronization after insertion — user changes to either warehouse are retained

### Logic
```python
if doc.wip_warehouse:
    doc.scrap_warehouse = doc.wip_warehouse
```

### Files Changed
- `tekson_manufacturing/services/work_order_service.py` — `set_warehouses()`

---

## Version 15.1.29 — Raw Material Loss % (RM Loss %) on BOM Item

**Date:** 2026-10-08  
**Status:** Released  
**Type:** Feature

### Changes
- **RM Loss % field on BOM Item**: New field `custom_rm_loss_pct` (Percent, 2 decimals, default 0%) to define expected raw material loss during manufacturing (cutting, trimming, forming wastage)
- **Material Request generation applies RM Loss**: Required Qty = Base Qty (BOM qty × WO qty) × (1 + RM Loss %)
- **New traceability fields on Material Request Item**:
  - `custom_bom_qty` (Qty as per BOM) — theoretical quantity from BOM without RM Loss %
  - `custom_rm_loss_pct` (RM Loss %) — read-only, from BOM Item
  - `custom_rm_loss_qty` (RM Loss Qty) — read-only, calculated loss quantity
  - `qty` — auto-calculated as Base Qty + RM Loss Qty (rounded up)
- **Manufacture Stock Entry applies RM Loss**: Raw material quantities in manufacture entry increased by RM Loss % to match transferred quantities
- **Sub-assembly support**: RM Loss % propagates through multi-level BOMs (skips sub-assemblies with own WOs)

### Files Changed
- `tekson_manufacturing/planning/material_planning_service.py` — Core MR generation logic with RM Loss %
- `tekson_manufacturing/execution/execution_engine.py` — `apply_rm_loss_to_manufacture_entry()` for manufacture entries
- `tekson_manufacturing/patches/create_rm_loss_pct_fields.py` — Custom fields patch (BOM Item + MR Item)
- `tekson_manufacturing/patches/update_rm_loss_fields.py` — Read-only UI fields patch
- `tekson_manufacturing/public/js/material_request_rm_loss.js` — Client script for read-only UI fields
- `tekson_manufacturing/tekson_manufacturing/doctype/bom_bulk_creator/bom_bulk_creator.py` — BOM Item field support

---

## Version 15.1.25 — MR Qty Double-Counting Fix

## Version 15.1.25 — MR Qty Double-Counting Fix

**Date:** 2026-09-12  
**Status:** Released  
**Type:** Bug Fix

### Problem
MR quantities were inflated (e.g., Aluminium Coil 0.2*110 = 74 kg instead of expected 5.736 kg).

### Root Cause
`_explode_bom` recursively expanded ALL sub-assemblies. When multiple WOs existed for the same Production Plan, raw materials were counted at every level of the BOM hierarchy.

### Fix
- Added `wo_bom_nos` parameter to `_explode_bom()` and `_get_raw_bom_items()`
- `generate_daily_material_requests()` builds set of BOMs with their own WOs
- When a sub-assembly's BOM is in `wo_bom_nos`, skip recursion — that WO requests its own materials

### Files Changed
- `planning/material_planning_service.py` — `_explode_bom()`, `_get_raw_bom_items()`, `generate_daily_material_requests()`

---

## Version 15.1.26 — Source Warehouse Contains Match Fix

**Date:** 2026-09-12  
**Status:** Released  
**Type:** Bug Fix

### Problem
After qty fix, MR still showed only 3 items (70 MISSING). `_is_source_warehouse` checked exact match "Raw Material Stores" but warehouse name was "Raw Material Stores - TPL".

### Fix
- `_is_source_warehouse()` now uses contains match: `"Raw Material Stores" in wh_name`
- `_get_default_source_warehouse()` uses contains fallback query
- Handles warehouse names with location suffixes (e.g., "- TPL")

### Files Changed
- `planning/material_planning_service.py` — `_is_source_warehouse()`, `_get_default_source_warehouse()`

## Version 15.1.30 — Work Order Completion & Job Card Status Fixes

**Date:** 2026-10-10  
**Status:** Released  
**Type:** Bug Fix / Feature

### Changes
- **WO Completion Fixes**: Fixed source warehouse logic to only override if material was actually transferred to WIP; otherwise preserves original source (e.g., Raw Materials Stores)
- **FG Warehouse Fix**: Finished goods now correctly set to BOM's `target_fg_warehouse` (via `wo.fg_warehouse`) with fallback to WIP warehouse
- **Manufacture Stock Entry Permissions**: Added `ignore_permissions=True` for system-generated Stock Entry creation, allowing line supervisors to complete WOs
- **RM Loss % in Manufacture Entry**: Applied RM Loss % from BOM to raw material quantities in manufacture stock entry to match transferred quantities
- **WO Status Auto-Update**: Work Order status now automatically changes to "In Process" when first Job Card transitions to "Work In Progress" (on Job Card `on_submit` hook)
- **Warehouse Query Fix**: Fixed `warehouse_group_name` → `warehouse_group` for Frappe 15.122.0 compatibility

### Files Changed
- `tekson_manufacturing/execution/execution_engine.py` — Fixed `complete_work_order()` source warehouse, FG warehouse, RM Loss %, permissions
- `tekson_manufacturing/utils/job_card_utils.py` — Added `update_wo_status_on_jc_start()` function
- `tekson_manufacturing/hooks.py` — Registered `update_wo_status_on_jc_start` in Job Card `on_submit` hook

---

## Version 15.1.31 — Material Transfer Pick List Report

**Date:** 2026-10-12
**Status:** On `develop` and `main` (v15.1.31)
**Type:** Bug Fix / Feature

### Problem
The report opened with no filter fields, then with filters but no rows
("Nothing to show"), even though the query returned 35 rows from the console.

### Root Causes
1. **Report JS never loaded.** Frappe reads Script Report JS from
   `<app>/<module>/report/<scrub(name)>/<scrub(name)>.js`
   (`frappe.desk.query_report.get_script`). The JS was not there, so
   `report_doc.filters` was never applied and the filter form was not built.
2. **Python module path did not resolve.** `Report.execute_module()` uses
   `get_report_module_dotted_path` →
   `<app>.<module>.report.<scrub(name)>.<scrub(name)>.execute`. The
   implementation only existed under `tekson_manufacturing/reports/`.
3. **Prepared-report flip.** `Report.execute_script_report()` arms a 15s timer
   that sets `prepared_report = 1`. The prepared branch returns no
   `columns`/`result`, which the UI shows as *"Nothing to show"*.
4. **Open WO filter too narrow.** `Closed` and `Cancelled` Work Orders were not
   excluded, so finished/closed orders still listed materials.

### Fixes
- Added the conventional report JS with `from_date` / `to_date` filters
- Added the conventional report `.py` entry point (re-exports the
  implementation in `reports/`)
- Pinned `prepared_report = 0` and `disable_prepared_report_automation = 1`
  in the report JSON
- Widened defaults to `2026-01-01` … `2026-12-31`
- Work Order filter is now `status NOT IN ('Completed','Closed','Stopped','Cancelled')`
  with `docstatus = 1`, so only **open** WOs build the material list

### Files Changed
- `tekson_manufacturing/tekson_manufacturing/report/material_transfer_pick_list/material_transfer_pick_list.js` — filter definitions
- `tekson_manufacturing/tekson_manufacturing/report/material_transfer_pick_list/material_transfer_pick_list.py` — Frappe entry point
- `tekson_manufacturing/tekson_manufacturing/report/__init__.py`
- `tekson_manufacturing/tekson_manufacturing/report/material_transfer_pick_list/__init__.py`
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.py` — open-WO filter
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.json` — `prepared_report`, `disable_prepared_report_automation`, `javascript`, filter defaults
- `docs/MATERIAL_TRANSFER_PICK_LIST_REPORT.md` — new report documentation

### Site Repair (required on already-deployed sites)
```python
frappe.db.set_value('Report', 'Material Transfer Pick List', {
    'prepared_report': 0,
    'disable_prepared_report_automation': 1,
    'javascript': '',
})
frappe.db.commit()
frappe.clear_cache()
```

---

## Version 15.1.31 — Demand-Driven Split Routing (Dual Target FG Warehouse)

**Date:** 2026-10-14
**Status:** On `develop` (v15.1.31)
**Type:** Feature

### Requirement
A single component BOM must be able to feed two destination warehouses
(e.g., Core End Plate 100x100x20 → one unit to direct Assembly at
`WIP-Ralu In`, one unit to Sr. No. punching at `WIP-RP`) without
doubling the BOM quantity (BOM qty stays 1 so a single unit can always
be produced as a replacement part).

### Design
- **`target_fg_warehouse` (Target FG Warehouse 1)** — mandatory, unchanged.
- **`target_fg_warehouse_2` (Target FG Warehouse 2)** — new, optional
  custom field on the BOM header.
- When both are configured, each **BOM Item child row's `source_warehouse`**
  decides the destination:
  - matches Warehouse 1 → demand routes to the primary warehouse
  - matches Warehouse 2 → demand routes to the secondary warehouse
  - matches neither → the existing warehouse-flow error/validation still applies
- The Production Plan keeps such demand as **separate sub-assembly rows**
  (the combine key already includes `fg_warehouse`), so it creates
  **one Work Order per destination with its own quantity**
  (e.g., WO 1 → Warehouse 1 qty 10, WO 2 → Warehouse 2 qty 5).
  Stock transfers follow each WO's qty — no intra-WO split required.
- Split demand is computed from **immediate** BOM Item rows only
  (no multi-level recursion); demands from multiple parent BOMs stay
  separate rows and are never merged across destinations.

### Changes
- New patch `add_target_fg_warehouse_2` creates
  `BOM.target_fg_warehouse_2` and `BOM Bulk Creator.target_fg_warehouse_2`
  (Link → Warehouse, non-mandatory)
- `TeksonProductionPlan.set_sub_assembly_items_based_on_level()` routes
  each sub-assembly row's `fg_warehouse` by matching the consuming
  BOM Item `source_warehouse` against primary/secondary targets
- BOM Bulk Creator copies `target_fg_warehouse_2` to every generated BOM
  (`BOM_FIELDS`)
- `verify_bom_flow` accepts parent `source_warehouse` matching **either**
  target as a valid flow; a source matching neither still reports the
  existing mismatch error; summary now counts split-configured BOMs

### Files Changed
- `tekson_manufacturing/patches/add_target_fg_warehouse_2.py` — new patch
- `tekson_manufacturing/patches.txt` — patch registered
- `tekson_manufacturing/overrides/production_plan.py` — split FG routing
- `tekson_manufacturing/tekson_manufacturing/doctype/bom_bulk_creator/bom_bulk_creator.py` — `BOM_FIELDS`
- `tekson_manufacturing/scripts/verify_bom_flow.py` — primary/secondary match

### Deployment
Run `bench migrate` (creates the two custom fields). Existing BOMs are
**not** modified — end users update `target_fg_warehouse_2` manually where
split routing is required.

---

## Version 15.1.31 — Split Routing Diagnostic & Unrouted-Demand Warning

**Date:** 2026-10-14
**Status:** On `develop` (v15.1.31)
**Type:** Tooling + Guard

### Problem
UAT: releasing Core Assembly (1 × core end plate + 1 × core end plate sr.no.)
created only **one** core end plate Work Order instead of two
(`WIP-Ralu In` + `WIP-RP`), blocking the sr.no. Job Card — no raw material
reached `WIP-RP`. The demand silently merged because its `source_warehouse`
matched neither target, and nothing reported it.

### Changes
- **New** `scripts/diagnose_split_routing.py` — read-only `bench execute`
  diagnostic (`diagnose` for a Production Plan, `diagnose_bom` for one BOM
  tree). Reports:
  1. Environment — custom field present, `TeksonProductionPlan` registered,
     `_route_split_fg_warehouse` deployed, app version
  2. BOM config — every dual-target demand vs its parent `source_warehouse`,
     plus rows with no BOM No linked (demand never exploded)
  3. Prediction — re-runs `Production Plan.get_sub_assembly_items()` in
     memory (**never saved**) and prints the Work Orders that would be created
  4. Verdict — `OK` / `CONFIG_MISMATCH` / `STALE_ROWS` (plan exploded before
     config or old workers — remedy: restart + re-run Get Sub Assembly Items)
     / `PATCH_NOT_RUN` / `OVERRIDE_NOT_ACTIVE`, each with concrete remedies
- **`overrides/production_plan.py`** — `_route_split_fg_warehouse` now shows a
  *Split Routing Warning* msgprint naming every dual-target demand whose
  source matches neither Target 1 nor Target 2, instead of silently keeping
  the default warehouse and merging into one Work Order
- Non-dual-target BOMs are untouched: one Work Order, primary target

### Files Changed
- `tekson_manufacturing/scripts/diagnose_split_routing.py` — new
- `tekson_manufacturing/overrides/production_plan.py` — unrouted-demand warning

### Usage
```
bench --site <site> execute tekson_manufacturing.scripts.diagnose_split_routing.diagnose --args '["<Production Plan>"]'
bench --site <site> execute tekson_manufacturing.scripts.diagnose_split_routing.diagnose_bom --args '["<BOM>"]'
```

---

## Version 15.1.32 — Job Card Slowness Overhaul & Work Order Cancel Revert

**Date:** 2026-10-21
**Status:** On `develop` (v15.1.32)
**Type:** Performance + Correctness

### Problem
UAT: Job Card **Start** and Job Card **execution** intermittently hung or threw
"server busy" errors. Root causes were all write amplification on the request
thread:

1. The five readiness status fields were recomputed and saved multiple times
   per Job Card save (validate hook + readiness cascade), and the readiness
   engine called `jc.save()` — re-entering the very validate hook that triggered it.
2. Inter-department Stock Entries were created **inline** during evaluation,
   so a shortage turned one Job Card start into a full Stock Entry submit.
3. `refresh_work_order` / `refresh_next_job_card` did a `frappe.get_doc` per
   Job Card, and material readiness ran per-item Bin / BOM / child-WO queries.
4. `frappe.log_error()` INSERTs an Error Log row on **every** call and it was
   used for ordinary success/skip breadcrumbs — an Error Log write per Job Card.
5. WO-wide readiness refreshes ran synchronously on the submit path.
6. **Cancel bug:** `ExecutionEngine.update_work_order_status` blind-wrote
   `status = "Completed"`, so cancelling a Job Card or Stock Entry marked the
   Work Order Completed — even though ERPNext core had just correctly reverted it.

### Changes
- **Single status mapping** — `JobCardService.compute_status_fields()` is now
  the one source of truth for the five readiness fields, shared by the validate
  hook and every refresh; evaluation is cached once per Job Card per save.
- **Read-only readiness** — `JobCardReadinessEngine.apply_result_to_job_card()`
  diffs only the changed readiness fields and writes them with `db.set_value`;
  it **never** calls `jc.save()`, so a refresh can no longer re-trigger validation.
- **Plan-only transfers** — evaluation plans inter-department transfers
  (BOM `target_fg_warehouse` / `_2`, live Bin check) and hands them to
  `execute_inter_department_transfer`, a deduplicated background job that
  re-reads live stock, is idempotent (outstanding = required − Bin(target) −
  draft SEs) and re-plans its source at run time.
- **Batched queries** — one Bin query, one BOM query and one child-WO SQL per
  evaluation replace the per-item loops; refresh paths use lightweight
  `get_all` instead of `get_doc` per Job Card.
- **Logging cleanup** — `log_mes_event()` routes ERROR/CRITICAL to
  `frappe.log_error` and everything else to the logger; success/skip
  breadcrumbs demoted to `logger.debug/info`. Real failures and security
  audit events still hit the Error Log.
- **Queued refreshes** — WO-submit, SE-submit and Job Card completion now
  enqueue `refresh_work_order_job` on the short queue
  (`mes-wo-refresh::{wo}`, deduplicated, after-commit, synchronous under
  `bench run-tests`); a re-entrancy guard prevents nested loops.
- **Work Order cancel reverts** — `update_work_order_status` /
  `refresh_work_order_status` now delegate to ERPNext's canonical
  `WorkOrder.update_status()` (docstatus / produced qty / transferred qty)
  instead of force-writing "Completed". `on_job_card_cancel` and
  `on_stock_entry_cancel` recompute the status **and** queue a readiness
  refresh so downstream Job Cards revert too. Closed/Stopped Work Orders are
  left untouched. `api.work_order.refresh_work_order_status` returns the
  resulting status. Fixed `WorkOrderService.refresh_status`, which called a
  non-existent `wo.set_status()` (Work Order is a plain `Document`, not a
  `StatusUpdater`) and raised `AttributeError`.
- **New diagnostics** — `scripts/diagnose_mes_performance.py`, a read-only
  `bench execute` report: retired Server Scripts, Error Log volume, index
  candidates, queue health, readiness snapshot and a consistency spot-check
  comparing stored `custom_*` fields against a live evaluation.

### Files Changed
- `tekson_manufacturing/services/job_card_service.py` — `compute_status_fields`, cached evaluation, `refresh_status` fix
- `tekson_manufacturing/readiness/job_card_readiness.py` — field-diff apply, transfer enqueue, queued WO refresh
- `tekson_manufacturing/readiness/material_readiness.py` — batched queries, transfer planning/execution, queue helper
- `tekson_manufacturing/execution/execution_engine.py` — status recompute (cancel revert), cancel readiness refresh
- `tekson_manufacturing/api/work_order.py` — `refresh_work_order_status` recompute + returned status
- `tekson_manufacturing/mes/mes_coordinator.py`, `mes/dataclasses.py`, `utils/`, `services/permission_service.py`, `services/stock_service.py`, `api/job_card_start.py` — queued refreshes, `pending_transfers`, logging cleanup
- `tekson_manufacturing/scripts/diagnose_mes_performance.py` — new
- `tekson_manufacturing/tests/test_status_mapping.py` — new (pure unit tests, no DB)

### Usage
```
bench --site <site> execute tekson_manufacturing.scripts.diagnose_mes_performance.run
bench --site <site> run-tests --module tekson_manufacturing.tests.test_status_mapping
```

---

## Version 15.1.33 — Job Card Dependency Lookup on Draft Job Cards

**Date:** 2026-10-21
**Status:** On `develop` (v15.1.33)
**Type:** Bug Fix

### Problem
Starting a Job Card failed with:

```
Cannot start Punching: Previous operation Job Card not found.
Complete None first.
```

Site diagnosis (WO of `JC-WO/261021/0113-002`): sequences were correct
(`1, 2`), but **both Job Cards were draft (`docstatus = 0`)** — this project
starts Job Cards before submitting them (status `Open` → `Work In Progress`).
The previous-operation queries filtered `AND docstatus = 1`, so the
predecessor was invisible and returned "not found".

The same `None` also poisoned the status mapping
(`dependency_ok = not previous_operation or ... == "Completed"`), which read a
failed lookup as "first operation" — which is why
**"Awaiting Previous Operation" never appeared** and only material-driven
statuses were shown.

### Changes
- `JobCardRepository.get_previous_operation`, `JobCardRepository.get_next_operation`
  and `JobCardService.get_previous_operation_status` now filter
  `docstatus != 2` (include draft + submitted, exclude cancelled) — matching
  the readiness refresh chain (`refresh_work_order` / `refresh_next_job_card`),
  which already used `docstatus != 2`.
- Start-blocked message no longer prints "Complete None first." — when no
  previous Job Card name exists it falls back to the dependency diagnostic
  ("Cannot find previous operation Job Card. Check Work Order routing
  configuration.").

### Files Changed
- `tekson_manufacturing/repositories/job_card_repository.py` — prev/next lookup filter
- `tekson_manufacturing/services/job_card_service.py` — display-path lookup filter
- `tekson_manufacturing/utils/job_card_utils.py` — start-blocked message

### Expected Behavior (reference WO .../0113)
- `JC-WO/261021/0113-002` (Punching, draft, seq 2) now finds
  `JC-WO/261021/0113-001` (Shearing, draft, status `Open`) →
  `custom_start_status` = "Awaiting Previous Operation"; start blocked with
  "Previous operation not complete: Open. Complete JC-WO/261021/0113-001 first."
- Once Shearing completes, the completion refresh finds sequence 2 (draft
  included) and JC-002 re-evaluates to Ready to Start / Awaiting Material.

---

## Version 15.1.34 — Floor Roles Allowed for MES Execution

**Date:** 2026-10-21
**Status:** On `develop` (v15.1.34)
**Type:** Bug Fix / Permission

### Problem
Completing a Job Card as a user with the custom role **Line Supervisor** failed:

```
Security Event: JOB_CARD_COMPLETE_ERROR
This action requires one of these roles: Manufacturing User,
Manufacturing Manager, Administrator
```

The MES execution gate (`validate_manufacturing_role`, called from the Job
Card-complete and Work-Order-submit coordinators) hardcoded ERPNext's
manufacturing roles only, while the production-floor executor roles on this
site are **Line Supervisor** and **Machine Operator**.

### Changes
- New `FLOOR_EXECUTION_ROLES` constant in `security/security_utils.py` —
  Manufacturing User, Manufacturing Manager, Line Supervisor, Machine
  Operator, Administrator — used by `validate_manufacturing_role` for both
  the JC-complete and WO-submit paths.

### Site setup reminder
The app gate only checks the role list. The two custom roles still need
standard DocType permissions in Role Permission Manager (Job Card:
read/write/submit; Work Order: read).

### Files Changed
- `tekson_manufacturing/security/security_utils.py`

---

## Version 15.1.35 — Role Model Alignment (Execution vs Release)

**Date:** 2026-10-23
**Status:** On `develop` (v15.1.35)
**Type:** Permission / Configuration

### Problem
The MES role gates and UI audiences still assumed ERPNext's stock
manufacturing roles, while the site now runs a 19-role hierarchy (Line
Supervisor, Machine Operator, Planning, Stores, Quality, Maintenance,
Design, ...):

- WO submit (production release) shared the JC-execution list, so Line
  Supervisor / Machine Operator could release Work Orders — outside their
  scope (operators execute JCs; JC submit auto-updates WO status server-side)
- The "Tekson Manufacturing" workspace was visible only to Stock/Manufacturing
  roles — none of the new roles saw the MES hub
- The Material Transfer Pick List report was similarly unreachable
- BOM Bulk Creator granted full CRUD including delete to Manufacturing User,
  while BOM ownership per the role model belongs to Design HOD / Engineer

### Changes
- `JC_EXECUTE_ROLES` — Line Supervisor, Machine Operator (+ legacy
  Manufacturing roles, Admin): Job Card complete path
- `WO_RELEASE_ROLES` — Planning HOD, Planning Engineer, Production
  Controller, General Manager (+ legacy, Admin): Work Order submit/release
  path; `validate_manufacturing_role()` now accepts an optional role list
- Workspace roles extended to the full management / planning / production /
  stores / quality / maintenance / design audience
- Material Transfer Pick List report: added Stores Manager/User, Receiving
  Stores User, Planning Engineer, Production Controller, Line Supervisor
- BOM Bulk Creator: added Design HOD (incl. delete) and Design Engineer
  (create/read/write)

### Deployment
`bench migrate` required (JSON role permissions sync on migrate), then
`bench restart`.

### Files Changed
- `tekson_manufacturing/security/security_utils.py` — role lists + optional arg
- `tekson_manufacturing/mes/mes_coordinator.py` — WO submit uses WO_RELEASE_ROLES
- `tekson_manufacturing/workspace/tekson_manufacturing/tekson_manufacturing.json`
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.json`
- `tekson_manufacturing/tekson_manufacturing/doctype/bom_bulk_creator/bom_bulk_creator.json`

---

## Version 15.1.36 — Daily Material Planning: Required Qty Bug Fix

**Date:** 2026-10-26
**Status:** On `develop` (v15.1.36)
**Type:** Bug Fix

### Problem
Material Requests generated from the Daily Material Planning page computed the
required quantity incorrectly whenever stock was already available in the
department WIP warehouse. Depending on how stock was distributed across the
day's Work Orders, the request either missed the balance needed to start the
Job Card entirely, requested less than the balance, or requested the full BOM
quantity while ignoring stock.

Root causes in `generate_daily_material_requests()`:

1. **Stock never deducted from Qty** — MR `qty` was the full theoretical
   BOM qty + RM Loss (commit `e998206` repurposed `base_qty` for reporting
   but the MR line still summed it into `qty`), so the accumulated shortage
   was computed and then discarded.
2. **Per-WO skip rule dropped requirements** — `if shortage <= 0: continue`
   was evaluated per Work Order against the *full* WIP balance. Stock that
   covered one WO individually (but not the day's total) caused that WO's
   requirement to vanish, so combined balances were never requested.
3. **Same stock counted repeatedly** — `in_wip` was re-read per WO
   occurrence without decrementing, and keys included `source_warehouse`, so
   stock was double-deducted when one item arrived from two source stores.
4. **Bin lookup used `warehouse LIKE '%WIP%'`** — stock in a target
   warehouse whose name does not contain "WIP" was invisible (counted as 0).

### Fix
- **Aggregate first, deduct once**: requirements are summed per
  `(target WIP, item)` across all Work Orders of the day, then
  `balance = required (incl. RM Loss) − stock in target WIP` is computed a
  single time. Only a balance `<= 0` skips the item.
- **MR `qty` = ceil(balance)** — the actual shortage, net of stock.
- Traceability fields keep their invariant when stock exists:
  `custom_bom_qty + custom_rm_loss_qty = balance` (pre-ceil), split by the
  loss ratio, so the client script formula `loss = qty x pct / (1 + pct)`
  still holds. `custom_rm_loss_pct` stays the true BOM loss %.
- Multi-source items split the balance proportionally across source
  warehouses (stock deducted once, not per source).
- Bin stock is fetched for the exact `(item, target warehouse)` pairs in
  play instead of a `%WIP%` pattern.
- **Skips are now visible**: WOs without a WIP warehouse and items without a
  valid source warehouse (Raw Material Stores / BOF Stores) are returned in
  a `warnings` list and shown on the Material Planning page instead of being
  silently dropped.

### Verification
New unit suite `tekson_manufacturing/tests/test_material_planning_qty.py`
(8 tests, runs standalone without a bench site): all 8 fail-or-error against
the previous implementation (6 fail) and pass with the fix.

### Files Changed
- `tekson_manufacturing/planning/material_planning_service.py` — MP-002
  aggregate-then-deduct calculation + warnings
- `tekson_manufacturing/tekson_manufacturing/page/material_planning/material_planning.js`
  — show skipped-item warnings in results
- `tekson_manufacturing/tests/test_material_planning_qty.py` — new tests

---

## Version 15.1.37 — Operation-Driven Transfer Target Warehouse

**Date:** 2026-10-26
**Status:** On `develop` (v15.1.37)
**Type:** Bug Fix

### Problem
Material Requests generated from the Daily Material Planning page (and rows
in the Material Transfer Pick List report) sometimes targeted the wrong
department WIP warehouse: material consumed by an operation on a different
plant floor was sent to the Work Order header warehouse, which ERPNext
derives from the BOM's **first** operation's workstation. Multi-operation
BOMs span several plant floors, so the stock landed where no Job Card would
ever consume it.

The header warehouse was reached through two silent fallbacks:

1. `target_wh = jc_map.get((wo, operation)) or wo.wip_warehouse` — the Job
   Card map compared operation strings exactly, so a trailing whitespace (or
   a duplicate/split Job Card row with an empty WIP) caused a miss and the
   first-operation fallback won with no trace.
2. The Pick List report never read `BOM Item.operation` at all — it always
   used `wo.wip_warehouse`.

### Fix
New resolver `tekson_manufacturing/utils/operation_warehouse.py`:

- **Chain (mirrors Job Card creation in `job_card_utils`):**
  `BOM Item.operation` → matching `BOM Operation` row (whitespace tolerant)
  → `workstation_type` (or a direct workstation link) → first `Workstation`
  of that type → `plant_floor` → `WIP-{plant_floor} - TPL` (must exist).
- **Never the WO header for operation-bearing items:** when configuration
  cannot be resolved, the Job Card's `wip_warehouse` is used; if neither
  resolves, the item is **skipped with a visible warning** on the Material
  Planning page — never silently sent to the first-operation warehouse.
- **Configuration wins over a stale Job Card**, and the mismatch is surfaced
  as a warning ("re-save the Job Card to refresh its WIP warehouse").
- **Robust Job Card map:** operation keys whitespace-trimmed; on
  duplicate/split JCs the first non-empty `wip_warehouse` wins.
- Items exploded from a child BOM resolve their operation against the child
  BOM's routing first (`source_bom` propagated by `_explode_bom`), then the
  parent BOM.
- Items **without** an operation keep the previous behaviour (WO header WIP)
  but now emit a warning, since BOMs are expected to carry operations.
- Operation-bearing items no longer require a WO header WIP warehouse at all.
- Pick List report: same resolution rule, plus a new **Operation** column.

### Verification
`tekson_manufacturing/tests/test_material_planning_qty.py` extended to 22
tests (8 quantity + 8 target-resolution + 6 resolver contract), running
standalone without a bench site. 7 of the 8 new target tests fail against
the previous implementation; all 22 pass with the fix.

### Files Changed
- `tekson_manufacturing/utils/operation_warehouse.py` — new target resolver
- `tekson_manufacturing/planning/material_planning_service.py` —
  operation-driven target, whitespace-tolerant jc_map, new warnings,
  `source_bom` on exploded leaves
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.py`
  — operation-driven target + Operation column
- `tekson_manufacturing/tests/test_material_planning_qty.py` — 14 new tests

---

## Version 15.1.38 — Case-Insensitive Operation Matching

**Date:** 2026-10-27
**Status:** On `develop` (v15.1.38)
**Type:** Bug Fix / Hardening

### Problem
On UAT, Daily Material Planning skipped items with:

> Item … on Work Order …: warehouse for operation Tank Assembly could not
> be resolved — material skipped

while the same configuration resolved on the Test VM. The resolver compared
operation strings with only whitespace trimming, so any casing difference
between the BOM Item's `operation`, the `BOM Operation` routing row, or the
Job Card's `operation` (duplicate Operation masters such as
`Tank Assembly` vs `TANK ASSEMBLY`) produced a miss. A Job Card fallback
with different casing was missed for the same reason, leaving the item with
no target warehouse.

### Fix
- New `normalize_operation()` helper in `utils/operation_warehouse.py`:
  collapses internal whitespace and case-folds the operation name.
- `resolve_operation_warehouse()` matches `BOM Operation.operation` with
  that key (was: whitespace-trimmed only).
- The Job Card `wip_warehouse` map in both consumers is keyed with the same
  normalisation, so a JC whose operation casing differs from the BOM Item
  still provides the fallback.
- No change to the resolution chain, warnings, or the "never the WO header"
  rule.

### Verification
`tekson_manufacturing/tests/test_material_planning_qty.py` extended to 25
tests (8 quantity + 10 target-resolution + 7 resolver contract), all passing
standalone. The three new tests fail against the v15.1.37 code.

### Files Changed
- `tekson_manufacturing/utils/operation_warehouse.py` — `normalize_operation`
- `tekson_manufacturing/planning/material_planning_service.py` — normalised JC key
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.py`
  — normalised JC key
- `tekson_manufacturing/tests/test_material_planning_qty.py` — 3 new tests

---

## Version 15.1.39 — Tell the User *Which* Link Broke

**Date:** 2026-10-27
**Status:** On `develop` (v15.1.39)
**Type:** Bug Fix / Hardening

### Problem
v15.1.38 made operation matching case-insensitive, but UAT still skipped
items with:

> Item ALU- STD- 0049 on Work Order WO/261027/0321: warehouse for operation
> Tank Assembly could not be resolved — material skipped

The message said *that* the target could not be resolved, not *why*, so the
cause had to be chased with SQL. The resolution chain has five links
(BOM Operation row → workstation type → Workstation → `plant_floor` →
`WIP-{floor} - TPL`), any of which can be missing on a live site:

- the routing row exists but carries no `workstation_type` / `workstation`
- no `Workstation` is registered for that type
- the workstation has no `plant_floor`
- `WIP-{plant_floor} - TPL` does not exist (or is spelled
  `WIP - RP - TPL`, `WIP-RP-TPL`, …)
- no Job Card exists yet, or its Job Card exists but `wip_warehouse` was
  never saved

### Fix
- **Diagnostic reasons:** `resolve_operation_warehouse()` /
  `resolve_target_warehouse()` accept a `reasons` list and record every
  failed link. The Material Planning warning now reads
  `… could not be resolved (routing row 'Tank Assembly' of BOM 'BOM-…' has
  no workstation / workstation type; no Job Card WIP warehouse …) — material
  skipped`. The Pick List report logs the same reasons via
  `frappe.logger().warning()`.
- **Job Card workstation fallback:** when the Job Card's `wip_warehouse` is
  blank, its `workstation` → `plant_floor` → WIP warehouse is used — the same
  rule `set_wip_warehouse` applies on Job Card save. Both consumers now fetch
  `workstation` in the Job Card query.
- **Tolerant WIP warehouse naming:** when `WIP-{plant_floor} - TPL` does not
  exist, a *unique* variant of the same floor's WIP (e.g. `WIP - RP - TPL`)
  is accepted and logged; two or more candidates are never guessed.
- The Pick List report now calls the shared `resolve_target_warehouse()`
  instead of duplicating the fallback order.
- Resolution order and the "never the Work Order header warehouse for
  operation-bearing items" rule are unchanged; configuration still wins over
  a stale Job Card.

### Verification
`tekson_manufacturing/tests/test_material_planning_qty.py` extended to 30
tests (8 quantity + 12 target-resolution + 10 resolver contract), all passing
standalone. New coverage: Job Card workstation fallback (service + resolver),
unique/ambiguous WIP naming variants, and the skip warning naming the broken
link.

### Files Changed
- `tekson_manufacturing/utils/operation_warehouse.py` — reasons, workstation
  fallback, WIP name variants, `find_wip_warehouse` /
  `warehouse_for_workstation` helpers
- `tekson_manufacturing/planning/material_planning_service.py` — diagnostic
  skip warning, Job Card workstation fallback
- `tekson_manufacturing/reports/material_transfer_pick_list/material_transfer_pick_list.py`
  — shared resolver call + warning log
- `tekson_manufacturing/tests/test_material_planning_qty.py` — 5 new tests

### Release Notes
See `docs/V15.1.39_RELEASE_NOTES.md` — consolidates v15.1.34–v15.1.39
(role gates, MR qty, operation-driven target warehouse, case-insensitive
matching, diagnostic skip warnings) into the `v15.1.39` tagged release.

---

## Version 15.1.40 — Workstation Type Rotation

**Date:** 2026-10-29
**Status:** Released — `develop` + `main`, tag `v15.1.40` (UAT deployment pending)
**Type:** Feature

### Overview
Job Cards were always assigned the first Workstation of the required type
(alphabetically), so one machine absorbed all work while its siblings stayed
idle. v15.1.40 makes the **Workstation Type** on the BOM Operation the routing
key and rotates allocation across the eligible machines of that type, using a
shared selection service that a future capacity planner can reuse.

Python-only release: no doctype, field or permission JSON changes, so
deployment is `git pull` + `bench restart` (no `bench migrate` / `bench build`).

### Changes
- **Shared selection service:** `pick_workstation(workstation_type, reasons,
  candidates=...)` in `utils/job_card_utils.py` is the single decision point.
  The `candidates` argument is the integration seam for scheduling.
- **Selection order:** not at concurrent capacity
  (`active_load < production_capacity`) → fewest queued Job Cards
  (`open_load`) → least recently used → workstation name.
- **`active_load` vs `open_load`:** `active_load` counts Job Cards in
  `Work In Progress` / `On Hold` and is compared with `production_capacity`;
  `open_load` counts everything not `Completed` / `Cancelled` and is ordered
  before `last_used` so a batch of new Job Cards is spread across the type
  instead of stacking on one machine. It is never a hard availability filter,
  so future queued work cannot make a machine look unavailable.
- **`last_used` is actual production activity:** the Job Card's
  `actual_end_date`, or `NOW()` while a Job Card is still running. Queued Job
  Cards that never started do not count; cancelled Job Cards are ignored; a
  machine that has never run work sorts first.
- **Eligibility:** `Maintenance`, `Problem` and `Setup` are excluded. `Off`,
  `Idle` and `Production` remain eligible. Workstation status follows the Job
  Card lifecycle (ERPNext core): **starting a Job Card sets its machine to
  `Production`**, **completing that Job Card sets the machine back to `Off`**.
  `Setup` means a new machine is being set up / commissioned, `Problem` means a
  fault has been reported on it, and `Maintenance` means it is under
  maintenance. Those three block allocation until cleared; `Off` simply means
  the machine is free.
- **No scheduling override:** a workstation already on the Job Card (user or
  capacity-planner choice) is never replaced, and `scheduled_time_logs` are not
  touched. With capacity planning enabled, ERPNext's scheduling pick is
  respected; rotation requires it disabled.
- **Type-first routing:** BOM Operation `workstation_type` is resolved to its
  machine group; when the BOM Operation cannot be resolved the Job Card's copied
  `workstation_type` is used. Legacy machine-in-BOM rows are a preference —
  honoured when eligible, otherwise rotation falls back to that machine's type
  with the blocked machine logged.
- **Job Card save now evaluates its own operation.** The validate hook passed
  no `job_card` to the material engine, so saving a Job Card replaced the
  per-operation shortage list with the whole Work Order's list; the readiness
  refresh already used the per-operation evaluation. Both paths now evaluate
  the same scope. Surfaced by the diagnostics section 6 consistency check.
- **All machines at capacity:** the least loaded machine (fewest queued Job
  Cards) is still assigned so Work Order submission is never blocked, and a
  warning is logged. The overflow is reported by the diagnostic.

### Diagnostics
New read-only section 7 "Workstation routing" in
`scripts/diagnose_mes_performance.py`: capacity-planning setting plus recent
Job Cards that actually carry scheduled time logs, BOM Operations without a
Workstation Type, Workstation Types with no usable machine, machines excluded
by `Maintenance` / `Problem` / `Setup` (with status), types spanning multiple
plant floors (WIP-warehouse mapping risk),
and workstations above `production_capacity` (active/capacity/queued). Adds
`("tabJob Card", ["workstation", "docstatus"])` to the index candidates for DBA
review.
Sections 1 and 2 now resolve their field names from the doctype metadata
(`Server Script.reference_doctype`/`doctype_event`, `Error Log.method` instead
of the removed `title`), so the report runs cleanly on current Frappe v15.
Section 2 also reports the last-24-hour count and latest timestamp per title, so
a historical backlog is not mistaken for ongoing logging. Section 7 lists
Workstation Types that can rotate and the actual assignments of Job Cards
created in the last 24 hours, flagging a type whose recent cards all landed on
one machine.

### Verification
Offline stub suites for `pick_workstation()` and `allocate_workstation()` cover
true-LRU rotation, queued-vs-active semantics, concurrent capacity, the
`candidates` filter, blocked statuses, all-at-capacity fallback, cancelled-Card
exclusion, type-first vs legacy routing, pre-assigned preservation and blocked
machine fallback. `py_compile` and `ruff` clean on changed files. Concurrent
Job Card creation (same workload snapshot) is not covered offline and must be
tested on the Test Server.

On the Test Server, 134 Job Cards created by a bulk concurrent submission of 91
Work Orders rotated evenly: Accurate Cutting 2 per machine across 4; Corner
Cutting 5 / 5 / 5; Helicoil & Tapping 5 / 4 across 2 with the third machine in
`Maintenance`; Fin Forming and Cutting 2 / 2 / 1 / 1 across 4 with the fifth
machine in `Setup`. Both excluded machines received nothing. Single-machine
types stayed on their only machine. Consistency spot-check clean, no rotation
warning, no capacity overflow.

The same 134 cards came from a bulk concurrent submission of 91 Work Orders, so
this also covers concurrent allocation: every Job Card was created with a
machine of its operation's type and no new MES exception was logged.

### Files Changed
- `tekson_manufacturing/utils/job_card_utils.py` — workload metrics, eligibility
  helper, shared selection service, type-first allocation
- `tekson_manufacturing/scripts/diagnose_mes_performance.py` — workstation
  routing diagnostic, index candidate

### Release Notes
See `docs/V15.1.40_RELEASE_NOTES.md` and the review document
`V15.1.40_REVIEW_SUMMARY.md`.

---

## Related Documents

- PHASE1_STATUS_REPORT.md - Overall project status
- MES_IMPLEMENTATION_MATRIX.md - Sprint tracking
- VERSION_ROADMAP.md - Future version planning
- DOCUMENTATION_GOVERNANCE.md - Version control policy
