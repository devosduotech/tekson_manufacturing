"""Transaction-scoped Job Card capacity enforcement for MariaDB workstations."""

from contextlib import contextmanager

import frappe
from frappe import _
from frappe.utils import cint, escape_html, get_datetime, get_link_to_form

WORKSTATION_INDEX = "tekson_job_card_workstation"


class WorkstationOccupiedError(frappe.ValidationError):
    pass


def install_workstation_index():
    # Limit the locking scan to one workstation, even on small Job Card tables.
    frappe.db.add_index("Job Card", ["workstation"], index_name=WORKSTATION_INDEX)


def has_actual_start(row):
    if row.parentfield != "time_logs" or not row.from_time:
        return False
    try:
        start = get_datetime(row.from_time)
        return start is not None and start.year >= 1000
    except (TypeError, ValueError, OverflowError):
        return False


def occupies_workstation(doc):
    if not doc or doc.docstatus != 0 or doc.status in ("Cancelled", "Completed"):
        return False

    actual_logs = [row for row in doc.time_logs if has_actual_start(row)]
    # ERPNext can leave a *draft* in WIP after Complete closes its timer.
    # Closed actual history alone is not a running operation.
    return any(not row.to_time for row in actual_logs) or (doc.status == "Work In Progress" and not actual_logs)


@contextmanager
def _retry_on_lock_conflict():
    try:
        yield
    except (frappe.QueryTimeoutError, frappe.QueryDeadlockError):
        # A normal save might be holding one of the rows we need. MariaDB
        # snapshot isolation can also reject a locking read of a changed row.
        _retry_job_card()


def lock_workstation(workstation):
    """Lock the workstation and read its current Job Capacity."""
    if not workstation:
        return
    with _retry_on_lock_conflict():
        current = frappe.db.get_value(
            "Workstation", workstation, ["name", "production_capacity"],
            as_dict=True, for_update=True, order_by=None,
        )
    if not current:
        frappe.throw(
            _("Workstation {0} no longer exists. Reload the Job Card and try again.").format(
                escape_html(workstation)
            )
        )
    return max(1, cint(current.production_capacity))


def _retry_job_card():
    frappe.throw(_("The Job Card or its workstation is being updated. Reload the Job Card and try again."))


def lock_timer_job_card(doc):
    """Take the workstation lock before queuing for any Job Card row lock."""
    doc.check_permission("write")
    lock_workstation(doc.workstation)
    with _retry_on_lock_conflict():
        # Normal Frappe saves already hold the card before they touch the
        # workstation. Never wait on their card while holding its workstation.
        current = frappe.db.get_value(
            "Job Card", doc.name, ["workstation", "modified"],
            as_dict=True, for_update=True, wait=False, order_by=None,
        )

    # ERPNext reloads the card with a non-locking read. Do not let it act on a
    # stale snapshot (including a workstation reallocation or another timer).
    if not current or (current.workstation, current.modified) != (doc.workstation, get_datetime(doc.modified)):
        _retry_job_card()


def validate_workstation_availability(workstation, job_card=None):
    """Reject a new active draft when all of the workstation's slots are in use."""
    if not workstation:
        return

    capacity = lock_workstation(workstation)
    # Frappe uses DATETIME (blank values are NULL). Exclude MariaDB zero dates
    # as well as employee allocation rows stored in the same child DocType.
    actual_log = """
        log.parent = jc.name AND log.parenttype = 'Job Card'
        AND log.parentfield = 'time_logs' AND log.from_time >= '1000-01-01 00:00:00'
        AND DATE_ADD(log.from_time, INTERVAL 0 SECOND) IS NOT NULL
    """
    with _retry_on_lock_conflict():
        conflicts = frappe.db.sql(
            f"""
            SELECT jc.name
            FROM `tabJob Card` jc FORCE INDEX ({WORKSTATION_INDEX})
            WHERE jc.workstation = %(workstation)s AND jc.name != %(job_card)s
              AND jc.docstatus = 0 AND COALESCE(jc.status, '') NOT IN ('Cancelled', 'Completed')
              AND (
                EXISTS (
                    SELECT 1 FROM `tabJob Card Time Log` log
                    WHERE {actual_log} AND log.to_time IS NULL
                    FOR UPDATE NOWAIT
                )
                OR (jc.status = 'Work In Progress' AND NOT EXISTS (
                    SELECT 1 FROM `tabJob Card Time Log` log
                    WHERE {actual_log}
                    FOR UPDATE NOWAIT
                ))
              )
            LIMIT %(capacity)s FOR UPDATE NOWAIT
            """,
            {"workstation": workstation, "job_card": job_card or "", "capacity": capacity},
        )
    if len(conflicts) < capacity:
        return

    if capacity == 1:
        name = conflicts[0][0]
        card = escape_html(name)
        try:
            if frappe.has_permission("Job Card", "read", doc=name):
                card = get_link_to_form("Job Card", name, card)
        except frappe.DoesNotExistError:
            # The locking read can see a card newer than the request snapshot.
            pass
        frappe.throw(
            _("Workstation {0} is currently processing Job Card {1}.").format(
                escape_html(workstation), card
            )
            + "<br><br>"
            + _("Please pause or complete the existing Job Card before starting or resuming another Job Card on this workstation."),
            exc=WorkstationOccupiedError,
            title=_("Workstation Already Occupied"),
        )
    frappe.throw(
        _("Workstation {0} has no free Job Card slots (Job Capacity: {1}).").format(
            escape_html(workstation), capacity
        )
        + "<br><br>"
        + _("Please pause or complete a running Job Card before starting or resuming another on this workstation."),
        exc=WorkstationOccupiedError,
        title=_("Workstation Capacity Reached"),
    )
