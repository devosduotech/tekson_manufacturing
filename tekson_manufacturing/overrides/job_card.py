import json
from inspect import signature

import frappe
from erpnext.manufacturing.doctype.job_card.job_card import make_time_log as erpnext_make_time_log
from frappe import _

from tekson_manufacturing.utils.job_card_utils import validate_job_card_readiness
from tekson_manufacturing.utils.workstation_availability import (
    has_actual_start,
    lock_timer_job_card,
    occupies_workstation,
    validate_workstation_availability,
)


def _make_time_log(payload):
    args = frappe._dict(json.loads(payload) if isinstance(payload, str) else payload)
    if args.get("start_time") and not args.get("complete_time") and args.job_card_id:
        doc = frappe.get_doc("Job Card", args.job_card_id)
        lock_timer_job_card(doc)
        if doc.docstatus == 0:
            if any(has_actual_start(row) and not row.to_time for row in doc.time_logs):
                frappe.throw(
                    _("Job Card {0} already has a running time log. Reload the Job Card.").format(doc.name)
                )
            validate_workstation_availability(doc.workstation, doc.name)

    return erpnext_make_time_log(payload)


# Match the installed endpoint's argument name and HTTP-method restrictions.
_http_methods = frappe.allowed_http_methods_for_whitelisted_func[erpnext_make_time_log]
if "kwargs" in signature(erpnext_make_time_log).parameters:
    @frappe.whitelist(methods=_http_methods)
    def make_time_log(kwargs: str | dict):
        return _make_time_log(kwargs)
else:
    @frappe.whitelist(methods=_http_methods)
    def make_time_log(args):
        return _make_time_log(args)


class JobCardTimerMixin:
    """v16 Desk uses these document methods instead of make_time_log."""

    @frappe.whitelist()
    def start_timer(self, **kwargs):
        lock_timer_job_card(self)
        if self.docstatus == 0 and not self.is_paused:
            validate_workstation_availability(self.workstation, self.name)
            if not occupies_workstation(self):
                # v16 writes running logs/status before save's before_save hook.
                validate_job_card_readiness(self)
        return super().start_timer(**kwargs)

    @frappe.whitelist()
    def resume_job(self, **kwargs):
        lock_timer_job_card(self)
        if self.docstatus == 0 and self.is_paused and not occupies_workstation(self):
            validate_workstation_availability(self.workstation, self.name)
            validate_job_card_readiness(self)
        return super().resume_job(**kwargs)
