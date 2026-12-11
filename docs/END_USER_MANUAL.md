# Tekson Manufacturing — User Guide

**Version:** 1.1 (Draft) · **Updated:** December 2026 · **Product:** Tekson Manufacturing Execution System (MES) · **Platform:** ERPNext v15

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Getting Started](#2-getting-started)
3. [Bill of Materials (BOM) Management](#3-bill-of-materials-bom-management)
4. [Work Order & Production Execution](#4-work-order--production-execution)
5. [Material Planning & Transfers](#5-material-planning--transfers)
6. [Job Card Operations](#6-job-card-operations)
7. [Dashboards & Reports](#7-dashboards--reports)
8. [Troubleshooting](#8-troubleshooting)
9. [Glossary](#9-glossary)

---

## 1. Introduction

### What is Tekson Manufacturing?

Tekson Manufacturing is an add-on module for ERPNext that enhances your production workflow with:

- **Automated Job Card Readiness** — System automatically checks if materials are available and previous operations are complete before allowing you to start a job
- **Material Planning** — One-click Material Request generation grouped by department
- **BOM Bulk Creator** — Create complex multi-level Bills of Materials in minutes instead of hours
- **Production Dashboards** — Real-time visibility into production status, exceptions, and department workload

### Who is this guide for?

| Role | What you'll use |
|------|----------------|
| **Production Manager** | Dashboards, Material Planning, BOM Bulk Creator |
| **Store Operator** | Material Transfer Pick List, Material Requests |
| **Shop Floor Supervisor** | Job Card status, starting/completing operations |
| **System Administrator** | Configuration, Workstation setup |

---

## 2. Getting Started

### Logging In

1. Open your browser and go to your ERPNext URL (e.g., `https://your-site.com`)
2. Enter your username and password
3. You'll see the ERPNext home page

### Key Navigation

| What you need | Where to find it |
|---------------|-----------------|
| BOM Bulk Creator | Search bar → "BOM Bulk Creator" |
| Material Planning | Search bar → "Material Planning" or `/app/material-planning` |
| Work Orders | Manufacturing → Work Order |
| Job Cards | Manufacturing → Job Card |
| Material Requests | Stock → Material Request |
| MES Dashboard | `/mes/dashboard` |

### Understanding the Status Flow

Every Job Card goes through this status flow:

```
Awaiting Material / Awaiting Previous Operation
              ↓
        Ready to Start
              ↓
       Work In Progress
              ↓
         Completed
```

You **cannot** start a Job Card until the system shows **"Ready to Start"**.

---

## 3. Bill of Materials (BOM) Management

### 3.1 Creating a Multi-Level BOM (BOM Bulk Creator)

When you have a finished good that requires multiple sub-assemblies (each with their own BOM), use the **BOM Bulk Creator** to create all BOMs at once.

**Step 1: Create a New BOM Bulk Creator**

1. Search for "BOM Bulk Creator" in the search bar
2. Click **New**
3. Fill in the header:
   - **Item Code**: The finished good item (e.g., "R215 Combi Cooler")
   - **Qty**: Quantity to produce (default: 1)
   - **Company**: Your company name
   - **Target FG Warehouse**: Where finished goods will be stored

**Step 2: Add Items**

Switch to the **Sub Assemblies & Raw Materials** tab. Add each item as a row:

| Field | Description | Example |
|-------|-------------|---------|
| Item Code | The material or sub-assembly item | Aluminium Coil 0.2*110 |
| FG Item | Which parent item this belongs to (leave blank for root FG) | R215 Combi Cooler |
| Parent Row No | The row number of the parent item (leave blank for root) | — |
| Qty | Quantity needed per unit | 5.736 |
| Stock UOM | Unit of measure | Kg |
| Routing | Which routing this item follows | R215 Routing |
| Operation | Which operation in the routing | Core Assembly |
| Source Warehouse | Where to pick the material from | Raw Material Stores - TPL |

**Step 3: Build the Hierarchy**

To create sub-assemblies, add the sub-assembly item as a row with:
- **FG Item** = the parent item's item code
- **Parent Row No** = the row number of the parent

Example hierarchy:
```
Row 1: R215 Combi Cooler (root — no FG Item or Parent Row No)
Row 2: R215 OC → FG Item = R215 Combi Cooler, Parent Row No = 1
Row 3: Aluminium Coil 0.3*110 → FG Item = R215 OC, Parent Row No = 2
Row 4: R215 RAD → FG Item = R215 Combi Cooler, Parent Row No = 1
Row 5: Aluminium Coil 0.2*110 → FG Item = R215 RAD, Parent Row No = 4
```

**Step 4: Create Draft BOMs**

1. Click **Tools → Create Draft BOMs**
2. The system validates the hierarchy (checks for cycles, missing fields)
3. BOMs are created as **Draft** documents (bottom-up: sub-assemblies first, root last)
4. Status changes to **Completed** when all BOMs are created

**Step 5: Review and Submit**

1. Go to BOM list and find your newly created Draft BOMs
2. Open each Draft BOM and review the items
3. **Important:** Child BOM links (`bom_no` field) are left blank intentionally. You must manually link them:
   - Open the parent BOM
   - In the Items table, find the sub-assembly row
   - Set the `BOM No` field to the child BOM you created
4. Add any operations, quality templates, or cost details
5. **Submit** each BOM (sub-assembly BOMs first, then root BOM)

> **Note:** All BOMs are created as Draft. You must review and submit them before they can be used in Work Orders.

### 3.2 BOM Tree View

The **BOM Tree** tab shows your hierarchy visually. Use it to verify the parent-child relationships before creating BOMs.

---

## 4. Work Order & Production Execution

### 4.1 Creating a Work Order

**From Production Plan (Recommended):**

1. Go to Production Plan → Open a submitted plan
2. Click **Create → Work Order**
3. Work Orders are created with warehouses auto-set:
   - **FG Warehouse** = from BOM's target FG warehouse
   - **WIP Warehouse** = from first operation's workstation plant floor
   - **Scrap Warehouse** = same as WIP Warehouse (auto-copied on save)
   - **Source Warehouse** = Raw Material Stores

**Manual Creation:**

1. Go to Work Order → New
2. Select the Item Code (finished good)
3. Select the BOM
4. Set quantities and dates
5. Warehouses auto-populate based on the BOM and workstation configuration:
   - **WIP Warehouse** → from first operation's workstation
   - **Scrap Warehouse** → auto-copied from WIP Warehouse on save
   - **FG Warehouse** → from BOM's target FG warehouse
   - **Source Warehouse** → defaults to Raw Material Stores

### 4.2 Submitting a Work Order (Production Release)

When you **submit** a Work Order, the system:

1. Validates your permissions
2. Evaluates all Job Cards in the Work Order
3. Sets each Job Card's status:
   - **"Ready to Start"** — if materials are in WIP and no previous operation dependency
   - **"Awaiting Material"** — if materials are not yet in the WIP warehouse
   - **"Awaiting Previous Operation"** — if a previous operation must complete first

> **Important:** Submitting a Work Order is the "Production Release" step. Job Cards become visible to shop floor operators after this.

### 4.3 Work Order Statuses

| Status | Meaning |
|--------|---------|
| Draft | Work Order created but not yet released |
| Open | Released — production can begin |
| In Process | At least one Job Card is in progress |
| Completed | All Job Cards completed, finished goods produced |
| Cancelled | Work Order cancelled |

---

## 5. Material Planning & Transfers

### 5.1 Generating Material Requests

The Material Planning page creates Material Requests grouped by department WIP warehouse.

**Step 1: Open Material Planning**

- Search for "Material Planning" or go to `/app/material-planning`

**Step 2: Select Parameters**

- **Production Plan**: Choose the Production Plan to generate MRs for
- **Planned Start Date**: The date you want materials available (defaults to today)

**Step 3: Generate**

Click **Generate Material Requests**. The system:

1. Finds all incomplete Work Orders starting on that date
2. Calculates raw material requirements (skipping sub-assemblies with their own Work Orders)
3. **Resolves each item's target WIP warehouse from its operation**: the BOM Item's operation → that operation's workstation → its plant floor (e.g. `WIP-RP - TPL`). The Work Order's own (first-operation) warehouse is never used for items that carry an operation
4. **Applies RM Loss %**: For each raw material, if a RM Loss % is defined on the BOM Item, the required quantity is increased by that percentage (Required = Base × (1 + RM Loss %))
5. Totals the requirements across **all** of the day's Work Orders for each department
6. Checks what's already in each department's WIP warehouse
7. **Requests only the balance**: Qty = Required (incl. RM Loss %) − Available in WIP. Items are skipped only when the balance is zero or less
8. Groups items by target WIP warehouse (department)

**Step 4: Review Results**

You'll see a summary of created MRs:
- Each MR is grouped by department WIP warehouse
- Quantities are rounded up to whole numbers
- Each MR is linked to the Production Plan
- **Warnings** list anything skipped or downgraded (a Work Order without a WIP warehouse, an item without a valid source warehouse, an item whose operation warehouse could not be resolved, a BOM Item without an operation, or a Job Card whose WIP warehouse disagrees with the operation's configuration) so nothing disappears silently
- When an operation warehouse could not be resolved, the warning also says **which part of the configuration is missing** — for example *"routing row 'Tank Assembly' of BOM 'BOM-…' has no workstation / workstation type"*, *"no Workstation of type 'Milling-WS'"*, *"Workstation WS-1 has no plant floor"*, *"warehouse WIP-RP - TPL does not exist for plant floor RP"* or *"no Job Card WIP warehouse for operation … on this Work Order"*. Fix that one item (add the workstation to the routing row, set the workstation's plant floor, or create the WIP warehouse) and re-run the planning

### 5.1.1 RM Loss % on Material Requests

When Material Requests are generated, the following fields are populated for traceability:

| Field | Label | Description |
|-------|-------|-------------|
| **Qty as per BOM** | `custom_bom_qty` | Theoretical quantity from BOM (without RM Loss %) |
| **RM Loss %** | `custom_rm_loss_pct` | Expected raw material loss % from BOM Item (read-only) |
| **RM Loss Qty** | `custom_rm_loss_qty` | Calculated loss quantity = Qty as per BOM × RM Loss % (read-only) |
| **Qty** | `qty` | **Total quantity to request** = Qty as per BOM + RM Loss Qty (rounded up) |

**Example:** If BOM requires 26.6 kg of Aluminium Coil and RM Loss % = 3%:
- Qty as per BOM = 26.6 kg
- RM Loss % = 3%
- RM Loss Qty = 0.798 kg
- **Qty (requested) = 28** (rounded up from 27.398)

**When stock already exists in the WIP warehouse:** the quantities above show
the *balance* only. Example: if 10 kg is already in the WIP warehouse, the
balance is 27.398 − 10 = 17.398 kg → Qty = 18, and Qty as per BOM + RM Loss
Qty add up to the same 17.398 kg balance. RM Loss % stays as defined on the
BOM Item.

The Manufacture Stock Entry also uses the same quantities (BOM qty + RM Loss qty) so there's enough material for production including expected wastage.

### 5.2 Material Transfer Pick List

The Pick List report shows what materials need to be transferred and where.

**Step 1: Open the Report**

- Go to Work Order list → Click **Pick List** in the toolbar
- Or search for "Material Transfer Pick List"

**Step 2: Set Date Range**

- **From Date** and **To Date**: Filter by planned start date

**Step 3: Review the Report**

| Column | Meaning |
|--------|---------|
| Work Order | Which WO needs the material |
| Item Code | Material item |
| Item Name | Material description |
| Operation | The BOM operation that consumes this material |
| Required | Total quantity needed (includes RM Loss %) |
| Available | Quantity available at source warehouse |
| To Transfer | Quantity to transfer (Required − Already in WIP) |
| To (WIP) | Target WIP warehouse — the plant floor WIP of the item's **operation** (falls back to the Work Order WIP only when the item has no operation) |

The target warehouse follows the same rule as Material Planning: BOM
operation → workstation's plant floor → `WIP-{plant floor}`. If the
operation's warehouse cannot be resolved from configuration, the Job Card's
WIP warehouse is used; if that is also missing, the target cell is left
blank instead of guessing.

### 5.3 Creating a Material Transfer

1. From the Pick List, note the items and quantities
2. Go to Stock Entry → New
3. Set Purpose = **Material Transfer** or **Material Transfer for Manufacture**
4. Add items with:
   - **From Warehouse**: Raw Material Stores - TPL (or BOF Stores)
   - **To Warehouse**: The WIP warehouse from the Pick List
5. Submit the Stock Entry

**What happens after Material Transfer:**

- The system automatically detects the material transfer
- Job Cards in the affected Work Orders are re-evaluated
- If materials are now available, Job Card status changes from "Awaiting Material" to **"Ready to Start"**

### 5.4 How Material Availability Works

The system checks material availability **per Job Card operation**:

- Each BOM item can be assigned to a specific operation
- Only materials for that operation need to be in WIP before the Job Card can start
- Materials are checked against the **Bin** (actual stock) in the target WIP warehouse

---

## 6. Job Card Operations

### 6.1 Understanding Job Card Status

| Status | What it means | What to do |
|--------|--------------|------------|
| **Awaiting Material** | Materials not yet in WIP warehouse | Ask stores to transfer materials |
| **Awaiting Previous Operation** | Previous operation must complete first | Wait for prior Job Card to complete |
| **Ready to Start** | Material and dependency checks passed; workstation availability is checked when you start | Click **Start** |
| **Work In Progress** | Work has started; ERPNext v15 can still show this on a draft after its timer stops | Check the actual time logs if you need to confirm whether it is still running |
| **Completed** | Operation finished | System auto-refreshes next Job Card |

### 6.2 Starting a Job Card

1. Open the Job Card
2. Verify the status shows **"Ready to Start"**
3. Verify the assigned **Workstation**, then click **Start**. Use **Resume** if the card is paused.

**If the system blocks you**, it will show one of these messages:

| Error | Cause | Solution |
|-------|-------|----------|
| "Materials not available" | WIP warehouse doesn't have enough stock | Contact stores for material transfer |
| "Previous operation not complete" | Dependency not met | Wait for previous Job Card to complete |
| "Workstation Already Occupied" | Another Job Card is active on this workstation | Pause or complete the active card before starting or resuming this one |
| "Workstation Capacity Reached" | All configured Job Card slots are in use | Pause or complete a running card before starting or resuming this one |
| "Job Card not linked to Work Order" | Configuration issue | Contact administrator |

### 6.3 Completing a Job Card

1. Click **Complete** on the Job Card and enter the completed quantity when prompted.
2. Verify the running time logs have an end time.
3. Submit the Job Card when ready.

**What happens automatically:**

- System evaluates the **next** Job Card(s) in the sequence
- If the next Job Cards' materials are available and dependencies met, their status changes to "Ready to Start"
- If this was the **last** Job Card in the Work Order, the system automatically:
  - Creates a Manufacture Stock Entry
  - Moves finished goods to the FG warehouse
  - Marks the Work Order as "Completed"

### 6.4 Parallel Operations

If multiple Job Cards share the same sequence number, they can run in parallel
on different workstations or on the same workstation if it has a free slot.
As of v15.1.42, the Workstation's **Job Capacity** sets how many cards can run
there at once. Material, dependency, and ERPNext overlap checks still apply.

### 6.5 Job Card Custom Fields

| Field | Description |
|-------|-------------|
| Start Status | Current readiness status (shown to operators) |
| Can Start Operation | ✅ if all conditions met |
| Material Available | ✅ if materials are in WIP |
| Dependency Check | ✅ if previous operation is complete |
| Plant Floor | Which department/plant floor this JC belongs to |
| Operation Item | Which item this operation produces |
| Blocked By | What is preventing this JC from starting |

### 6.6 Automatic Workstation Allocation (v15.1.40)

When a Work Order is submitted, ERPNext creates its Job Cards and the system
assigns each one a machine. You do **not** choose the machine on the Work Order:
the BOM Operation names only a **Workstation Type**, and the system picks an
eligible machine of that type.

**How the machine is chosen**

1. A machine already set on the Job Card is kept (manual or capacity-planner choice).
2. Machines in `Setup` (new machine setup), `Problem` or `Maintenance` are skipped.
3. Machines below their configured **Job Capacity** are preferred for
   assignment. Capacity is checked again when work starts.
4. Among those, the machine with the **fewest open Job Cards**.
5. Then the machine that has been **idle the longest**, measured from actual
   production end time — a machine that has never run work is used first.
6. Then by name, so the outcome is repeatable.

This spreads a batch of Work Orders across the interchangeable machines of the
type instead of putting everything on the first one.

**What the workstation statuses mean**

| Status | Meaning | Can receive a queued assignment? |
|---|---|---|
| `Off` | Machine is not in production; not the same as out of service | ✅ Yes |
| `Production` | ERPNext reports the machine in production | ✅ Yes |
| `Idle` | Machine is available but not running work (manually set free state) | ✅ Yes |
| `Setup` | **New machine setup** — being installed/commissioned, not yet in production | ❌ No |
| `Problem` | A fault has been reported on the machine | ❌ No |
| `Maintenance` | Machine is under maintenance | ❌ No |

`Production` and `Off` are maintained by ERPNext. The Start and Resume checks
look at the Job Cards and their actual time logs, not just this status label.
`Setup`, `Problem` and
`Maintenance` are set by the administrator or maintenance team and must be
cleared when the machine is usable again; until then it receives no new Job
Cards.

**What must be configured**

- Every **Workstation**: Workstation Type, Plant Floor, and **Job Capacity**.
  Keep the default of `1` unless the machine can run more than one job safely.
- Every **BOM Operation** row: Workstation Type — this is the only routing key
  the allocation uses
- `Manufacturing Settings → Disable Capacity Planning` must stay ticked;
  ERPNext's own scheduling would otherwise choose a machine before allocation
  runs

A machine named directly on an old BOM Operation is treated as a *preference*:
it is used when eligible, otherwise the system falls back to that machine's
Workstation Type and logs the blocked machine.

**If a Job Card has no machine**

- Message: `no eligible Workstation of type '…'` — every machine of that type is
  in `Maintenance` / `Problem` / `Setup`, or no machine carries that type. Fix
  the machine status or its Workstation Type, then submit again.
- Existing Job Cards keep their machine — allocation is **not retroactive**. Set
  the machine manually if an existing card must move.
- Multiple cards can be planned onto the same machine. They remain queued until
  there is a free slot.

**Checking that rotation works**

Run the read-only diagnostic and look at section 7 "Workstation routing":

```bash
bench --site <site> execute tekson_manufacturing.scripts.diagnose_mes_performance.run \
  --args '[{"assignment_hours": 24}]'
```

It lists the eligible machines per type, excluded machines with their status,
and the machines used by recently created Job Cards. If a type with several
eligible machines shows all recent cards on one machine, rotation is not
happening — check that capacity planning is disabled.

### 6.7 Workstation Capacity

At capacity `1`, **Workstation Already Occupied** names the active Job Card.
If you have permission to read it, its ID is a link. At higher capacities,
**Workstation Capacity Reached** means all slots on the machine are in use.

1. Open the active card or ask its operator to check it.
2. When appropriate, use **Pause** to stop the timer temporarily or **Complete**
   to finish the operation. Closing the running time logs frees that card's
   slot; you do not need to submit the completed card just to free it.
3. Go back to your card and click **Start** or **Resume**. The same rule applies
   whether or not employees are selected.

If you see a message that the Job Card or workstation is being updated, reload
the card and retry. If you still cannot start and the active card is not
accessible to you, give its ID to your supervisor or administrator.

---

## 7. Dashboards & Reports

> **Note:** Dashboards and reports are planned features and are not yet available. The section below describes what will be built.

### 7.1 MES Dashboard (Planned)

**URL:** `/mes/dashboard` *(not yet implemented)*

The dashboard will show:

- **Production Status** — Count of Work Orders and Job Cards by status
- **Active Alerts** — Negative stock, stale Job Cards, material shortages
- **Recent Activity** — Recently completed Job Cards and Stock Entries
- **Department-wise Production** — Work Orders by department/WIP warehouse

### 7.2 Material Transfer Pick List (Planned)

**URL:** `/app/query-report/Material%20Transfer%20Pick%20List` *(not yet implemented)*

Will show materials to transfer for submitted Work Orders within a date range. Use this to plan daily material transfers.

### 7.3 Planner Intelligence (Planned)

Backend APIs are ready but no frontend page exists yet. Planned features:

| Feature | What it will show |
|---------|------------------|
| Planner KPIs | On-time %, readiness %, WO counts |
| Production Calendar | Upcoming WOs grouped by date |
| Exceptions | Overdue WOs, blocked JCs, material shortages |
| Department Workload | WO count and quantity per department |
| Stores KPIs | MR count, items short per department |

---

## 8. Troubleshooting

### Common Issues

**"Cannot start Job Card"**

1. Check the **Start Status** field on the Job Card
2. If "Awaiting Material" — check if materials are in the WIP warehouse
3. If "Awaiting Previous Operation" — check if the previous Job Card is completed
4. If "Workstation Already Occupied" or "Workstation Capacity Reached" — follow [section 6.7](#67-workstation-capacity)
5. If still blocked — give the exact message to the system administrator

**Material Request has wrong quantities**

- The system only requests the balance: required (incl. RM Loss %) − stock already in the target WIP warehouse
- If the WIP warehouse already covers an item's full requirement, that item is not requested at all
- Quantities are rounded up to whole numbers
- If an item seems missing, check the **warnings** on the Material Planning page — Work Orders without a WIP warehouse or items without a valid source warehouse are reported there

**BOM Bulk Creator fails**

- Check that all items have valid Item Codes
- Ensure Parent Row No is set for all non-root items
- Verify no circular references in the hierarchy
- Check the status field — if "Failed", review the Error Log

**Work Order warehouses are wrong**

- Warehouses auto-populate from BOM and Workstation configuration
- FG Warehouse comes from BOM's target FG warehouse
- WIP Warehouse follows each BOM item's operation → Workstation Type → Plant
  Floor (`WIP-{floor} - TPL`), not the Work Order's first operation (v15.1.37+)
- Source Warehouse defaults to "Raw Material Stores"

**Job Cards all land on one machine**

- Confirm `Manufacturing Settings → Disable Capacity Planning` is ticked — if
  ERPNext scheduling runs, its machine pick is respected
- Confirm the machines of that Workstation Type are not all in `Maintenance` /
  `Problem` / `Setup`
- Run the diagnostic (section 7) and read the recent assignment report: it groups
  Job Cards created in the last N hours by Workstation Type
- Existing Job Cards are not re-allocated; the rotation applies to newly created
  cards only

### Getting Help

- Check the **Error Log** in ERPNext for detailed error messages
- Contact your system administrator
- Refer to the internal testing guide for debug commands

---

## 9. Glossary

| Term | Definition |
|------|-----------|
| **BOM** | Bill of Materials — list of items needed to produce a finished good |
| **BOM Bulk Creator** | Tool to create multi-level BOM hierarchies in one step |
| **Work Order (WO)** | Instruction to produce a quantity of a finished good |
| **Job Card (JC)** | Individual operation within a Work Order |
| **Material Request (MR)** | Request to transfer materials from stores to production |
| **Stock Entry (SE)** | Document recording material movement between warehouses |
| **WIP Warehouse** | Work In Progress warehouse — where materials wait for production |
| **FG Warehouse** | Finished Goods warehouse — where completed products are stored |
| **Source Warehouse** | Where raw materials are stored (Raw Material Stores, BOF Stores) |
| **Plant Floor** | Physical production area (e.g., Weld, CNC, RA, RP) |
| **Routing** | Sequence of operations to produce an item |
| **Operation** | A single production step (e.g., Cutting, Welding, Assembly) |
| **Dependency** | Requirement that a previous operation must complete before the next can start |
| **Readiness** | System check of whether a Job Card can start (materials + dependencies) |
| **Production Plan** | Master plan scheduling which items to produce and when |
| **Bin** | Actual stock quantity of an item in a specific warehouse |
| **Pick List** | Report showing what materials to transfer and where |

---

## Appendix A: Warehouse Structure

```
Raw Material Stores - TPL     ← Source warehouse for raw materials
BOF Stores - TPL              ← Source for BOF items
WIP-Ralu Weld - TPL           ← Welding department WIP
WIP-Ralu In - TPL             ← Core assembly department WIP
WIP-CNC - TPL                 ← CNC department WIP
WIP-RA - TPL                  ← RA department WIP
WIP-RP - TPL                  ← RP (Folding) department WIP
WIP-W - TPL                   ← W (Shearing) department WIP
Finish Goods Stores - TPL     ← Completed products
Scrap Stores - TPL            ← Scrap materials
```

## Appendix B: Status Flow Diagrams

### Work Order Flow
```
Draft → Open → In Process → Completed
                  ↑              ↑
          (JC starts)    (Last JC completes)
```

### Job Card Flow
```
[Awaiting Material] ──┐
                      ├──→ Ready to Start → Work In Progress → Completed
[Awaiting Prev Op] ──┘
```

### Material Flow
```
Raw Material Stores → (Material Transfer) → WIP Warehouse → (Production) → FG Warehouse
```

---

*Document Version: 1.0 (Draft)*  
*Last Updated: September 2026*  
*Prepared by: OSDuo Tech LLP*
