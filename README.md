# Tekson Manufacturing MES

**Phase 1 — Manufacturing Execution System for ERPNext V15**

---

## Overview

Manufacturing Execution System (MES) for Teksons, built on ERPNext V15. Extends standard ERPNext Manufacturing with readiness evaluation, dependency validation, and automated workflow controls — without replacing ERPNext's inventory, costing, or backflush engine.

**Status:** Released on `main` and `develop`; double-start prevention confirmed on the testing environment. Production rollout pending.

**Version:** [v15.1.41](https://github.com/devosduotech/tekson_manufacturing/releases/tag/v15.1.41)

**Last Updated:** December 10, 2026

**Workstation availability:** Only one Job Card can run on a workstation at a time,
even if its production capacity is greater than one. Pause or complete the active
card before starting or resuming another. Multiple queued cards can still be
assigned to the same workstation. See the [operator guide](docs/END_USER_MANUAL.md#67-workstation-already-occupied)
and [release notes](docs/V15.1.41_RELEASE_NOTES.md).

---

## Features

- Material Readiness Engine — per-operation WIP stock evaluation
- Dependency Engine — sequential operation blocking
- Child Work Order validation — parent blocked until sub-assemblies complete
- Auto Work Order completion — last JC triggers Manufacture SE + WO closure
- Multi-department WIP — per-operation warehouse assignment
- Workstation Type rotation — Job Cards rotate across the eligible machines of the BOM Operation's type (capacity-aware, least-recently-used, never overrides a schedule) — see [Workstation allocation](#workstation-allocation)
- WO Consolidation — sub-assemblies grouped by planned start date
- Daily Material Planning — Material Requests per department WIP, quantities net of WIP stock, target warehouse driven by each BOM item's operation
- Material Transfer Pick List — open-WO raw material transfers, source → operation-driven department WIP
- Batch production rounding — fixed-yield BOM support
- Clear operator error messages — shows exactly what's blocking

### Workstation allocation

v15.1.40 makes the **Workstation Type** on the BOM Operation the routing key. A
Job Card is never pinned to one machine by the BOM:

- **Rotation:** machines not at concurrent capacity → fewest queued Job Cards →
  least recently used → name
- **Load model:** `active_load` (`Work In Progress` / `On Hold`) is compared with
  `Workstation.production_capacity`; `open_load` (any non-closed card) is the
  queue and is never a hard availability filter
- **`last_used` is real production activity** (`actual_end_date`, or "now" while
  running) — not Job Card creation; cancelled and never-started cards do not count
- **Excluded machines:** `Maintenance`, `Problem`, `Setup`. ERPNext sets the
  machine to `Production` when a card starts and updates the status as work
  progresses. `Off`, `Idle` and
  `Production` can all receive queued assignments. `Setup` means a **new machine being set
  up / commissioned**, `Problem` means a fault has been reported and
  `Maintenance` means the machine is under maintenance — those three are skipped
  until cleared.
- **Status is not availability:** the allocator counts open and active Job Cards
  on each machine; a free machine is never skipped just because its status is
  `Off`.
- **Never overridden:** user / planner / ERPNext scheduled picks are respected and
  `scheduled_time_logs` are not touched
- **Legacy machine-in-BOM rows** are a preference: fall back to that machine's
  type with a logged warning
- **All machines at capacity:** the least loaded machine is still assigned so Work
  Order submission is never blocked, with a warning reported by the diagnostic
- **Requires** `Manufacturing Settings → Disable Capacity Planning`; verify with
  `diagnose_mes_performance` section 7

Set up: give every **Workstation** a `workstation_type`, `plant_floor` and
`production_capacity`, and give every **BOM Operation** a `workstation_type`.
Production capacity is an allocation input, not permission to run multiple
cards at once. See [workstation allocation in the operator guide](docs/END_USER_MANUAL.md#66-automatic-workstation-allocation-v15140).

---

## Architecture

```
ERPNext Hooks (thin delegation)
    ↓
MES Coordinator (single entry point)
    ↓
Readiness Engine (Material + Dependency + Child WO)
    ↓
Execution Engine (SE creation + WO completion)
```

**Key Principles:**
- ERPNext remains system of record for inventory, costing, backflush
- MES governs execution, readiness, dependency validation
- Department WIP model (shared across WOs, Bin-level stock)
- No stock reservation — first-come, first-consume
- Production Plan immutable — demand vs production qty separate

---

## Installation

```bash
bench get-app https://github.com/devosduotech/tekson_manufacturing --branch main
bench --site [site-name] install-app tekson_manufacturing
bench --site [site-name] migrate
```

**Upgrading to v15.1.41:** After pulling the release, run
`bench --site <site> migrate` to install the workstation index, then run
`bench restart` to load the new Python code. No asset rebuild is required
for this release alone.

---

## License

Proprietary — Teksons

---

## Contact

OSDuo Tech LLP — Tekson Manufacturing MES — ERPNext V15
