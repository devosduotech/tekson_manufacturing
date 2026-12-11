"""Job Card timer and save integration tests (requires an isolated MariaDB test site)."""

import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier, Event
from unittest.mock import patch
from uuid import uuid4

import frappe
from frappe.utils import now_datetime

try:
    from frappe.tests import IntegrationTestCase
except ImportError:  # v15
    IntegrationTestCase = unittest.TestCase

from tekson_manufacturing.overrides.job_card import make_time_log
from tekson_manufacturing.utils import workstation_availability
from tekson_manufacturing.utils.workstation_availability import (
    WorkstationOccupiedError,
    validate_workstation_availability,
)

CORE_METHOD = "erpnext.manufacturing.doctype.job_card.job_card.make_time_log"


class TestWorkstationAvailability(IntegrationTestCase):
    def setUp(self):
        super().setUp()
        self.start = now_datetime().replace(microsecond=0)
        prefix = f"ws-test-{uuid4().hex[:12]}"
        self.stations = [f"{prefix}-{i}" for i in (1, 2)]
        self.cards = [f"{prefix}-jc-{i}" for i in (1, 2, 3)]
        self.extra_card = f"{prefix}-jc-4"
        self.work_order = f"{prefix}-wo"
        self.company = f"{prefix}-company"
        self.warehouse = f"{prefix}-warehouse"
        self.operation = f"{prefix}-operation"
        self.addCleanup(self._clean)
        # This UAT-only custom field is not shipped by the app. On a vanilla
        # bench, skip just the unrelated plant-floor hook.
        if not frappe.get_meta("Workstation").has_field("plant_floor"):
            hook = patch("tekson_manufacturing.utils.job_card_utils.set_wip_warehouse")
            hook.start()
            self.addCleanup(hook.stop)

        for dt, name in (
            ("Company", self.company), ("Warehouse", self.warehouse), ("Operation", self.operation),
            ("Work Order", self.work_order),
        ):
            frappe.new_doc(dt).update({"name": name}).db_insert()
        for station in self.stations:
            frappe.new_doc("Workstation").update({
                "name": station, "workstation_name": station, "production_capacity": 1, "status": "Off",
            }).db_insert()
        for card, station in zip(
            [*self.cards, self.extra_card], [self.stations[0], *self.stations, self.stations[0]], strict=True
        ):
            frappe.new_doc("Job Card").update({
                "name": card, "workstation": station, "status": "Open",
                "operation": self.operation, "company": self.company, "wip_warehouse": self.warehouse,
                "work_order": self.work_order, "for_quantity": 1,
            }).db_insert()
        frappe.db.commit()

    def _clean(self):
        frappe.db.rollback()
        cards = [*self.cards, self.extra_card]
        frappe.db.delete("Job Card Time Log", {"parent": ["in", cards]})
        frappe.db.delete("Job Card", {"name": ["in", cards]})
        frappe.db.delete("Workstation", {"name": ["in", self.stations]})
        for dt, name in (
            ("Work Order", self.work_order), ("Operation", self.operation),
            ("Warehouse", self.warehouse), ("Company", self.company),
        ):
            frappe.db.delete(dt, {"name": name})
        frappe.db.commit()

    def _timer(self, card, action="Work In Progress", minutes=0, *, json_payload=False):
        if frappe.get_meta("Job Card").has_field("is_paused"):
            doc = frappe.get_doc("Job Card", card)
            when = self.start + timedelta(minutes=minutes)
            if action == "On Hold":
                return doc.pause_job(end_time=when)
            if action == "Resume Job":
                return doc.resume_job(start_time=when)
            if action == "Work In Progress":
                return doc.start_timer(start_time=when)
            # v16 completion normally comes from the quantity dialog.
            return doc.add_time_logs(to_time=when, completed_qty=1, employees=[])
        payload = {"job_card_id": card, "status": action}
        timestamp = str(self.start + timedelta(minutes=minutes))
        if action in ("On Hold", "Complete"):
            payload.update(complete_time=timestamp, completed_qty=int(action == "Complete"))
        else:
            payload.update(start_time=timestamp, employees=[])
        return make_time_log(json.dumps(payload) if json_payload else payload)

    def _running(self, card):
        return [row for row in frappe.get_doc("Job Card", card).time_logs if row.from_time and not row.to_time]

    def _log(self, card, parentfield="time_logs", *, with_start=True):
        frappe.new_doc("Job Card Time Log").update({
            "name": uuid4().hex[:16], "parent": card, "parenttype": "Job Card",
            "parentfield": parentfield, "from_time": self.start if with_start else None, "idx": 1,
        }).db_insert()

    def _blocked(self, card, action="Work In Progress", minutes=0):
        with self.assertRaisesRegex(WorkstationOccupiedError, self.stations[0]):
            self._timer(card, action, minutes)
        frappe.db.rollback()

    def _set_capacity(self, capacity):
        frappe.db.set_value("Workstation", self.stations[0], "production_capacity", capacity)
        frappe.clear_document_cache("Workstation", self.stations[0])
        frappe.db.commit()

    def test_start_pause_complete_resume_and_submit_cancel(self):
        a, b, c = self.cards
        self.assertEqual(frappe.override_whitelisted_method(CORE_METHOD),
                         "tekson_manufacturing.overrides.job_card.make_time_log")
        self.assertIsNone(self._timer(a, json_payload=True))
        frappe.db.commit()
        self.assertEqual([row.employee for row in self._running(a)], [None])
        self._blocked(b)
        self._timer(c)
        self._timer(a, "On Hold", 1)
        self._timer(b, minutes=2)
        frappe.db.commit()
        self._blocked(a, "Resume Job", 2)
        self._timer(b, "Complete", 3)
        self.assertFalse(self._running(b))
        self._timer(a, "Resume Job", 4)
        # b is not running: its submission/cancellation must not be blocked by a.
        frappe.get_doc("Job Card", b).submit()
        self.assertEqual(frappe.db.get_value("Job Card", b, "docstatus"), 1)
        frappe.get_doc("Job Card", b).cancel()
        self.assertEqual(frappe.db.get_value("Job Card", b, "docstatus"), 2)
        self.assertEqual(len(self._running(a)), 1)

    def test_capacity_two_allows_parallel_start_and_resume_after_slot_frees(self):
        a, b, _ = self.cards
        queued = self.extra_card
        self._set_capacity(2)
        self._timer(a)
        self._timer(b, minutes=1)
        frappe.db.commit()
        self.assertTrue(self._running(a))
        self.assertTrue(self._running(b))
        with self.assertRaisesRegex(WorkstationOccupiedError, "Job Capacity: 2"):
            self._timer(queued, minutes=1)
        frappe.db.rollback()

        self._timer(a, "On Hold", 2)
        self._timer(queued, minutes=3)
        frappe.db.commit()
        self._blocked(a, "Resume Job", 4)
        self._timer(queued, "Complete", 5)
        self._timer(a, "Resume Job", 6)
        self.assertTrue(self._running(a))
        self.assertTrue(self._running(b))

    def test_capacity_counts_cards_not_open_time_logs(self):
        a, b, _ = self.cards
        self._set_capacity(2)
        self._log(a)
        self._log(a)
        validate_workstation_availability(self.stations[0], b)
        self._log(b)
        with self.assertRaises(WorkstationOccupiedError):
            validate_workstation_availability(self.stations[0], self.extra_card)

    def test_zero_capacity_falls_back_to_one(self):
        a, b, _ = self.cards
        self._set_capacity(0)
        self._timer(a)
        frappe.db.commit()
        self._blocked(b)

    def test_status_and_actual_log_filters(self):
        a, b, _ = self.cards
        self._log(a, "employee", with_start=False)
        self._log(a, "employee")  # Even a timestamp is not an actual log here.
        self._log(a, with_start=False)
        validate_workstation_availability(self.stations[0], b)
        self._log(a)  # Open status does not hide an unfinished actual log.
        frappe.db.commit()
        self._blocked(b)
        for status, docstatus in (("Completed", 0), ("Cancelled", 0), ("Cancelled", 2)):
            frappe.db.set_value("Job Card", a, {"status": status, "docstatus": docstatus})
            validate_workstation_availability(self.stations[0], b)
        frappe.db.delete("Job Card Time Log", {"parent": a})
        frappe.db.set_value("Job Card", a, {"status": "Work In Progress", "docstatus": 0})
        validate_workstation_availability(self.stations[0], a)
        with self.assertRaises(WorkstationOccupiedError):
            validate_workstation_availability(self.stations[0], b)

    def test_document_save_blocks_new_occupancy_and_reassignment(self):
        a, b, c = self.cards
        # A draft in progress without logs occupies a slot in Tekson even
        # though ERPNext's time-log overlap check has no interval to reject.
        frappe.db.set_value("Job Card", a, "status", "Work In Progress")
        self._timer(c)
        frappe.db.commit()
        doc = frappe.get_doc("Job Card", b)
        doc.append("time_logs", {"from_time": self.start})
        with self.assertRaises(WorkstationOccupiedError):
            doc.save()
        frappe.db.rollback()
        doc = frappe.get_doc("Job Card", c)
        doc.workstation = self.stations[0]
        with self.assertRaises(WorkstationOccupiedError):
            doc.save()

    def test_document_save_can_fill_second_slot_but_not_exceed_it(self):
        a, b, c = self.cards
        self._set_capacity(2)
        frappe.db.set_value("Job Card", a, "status", "Work In Progress")
        self._timer(c)
        frappe.db.commit()
        doc = frappe.get_doc("Job Card", b)
        doc.append("time_logs", {"from_time": self.start})
        doc.save()
        frappe.db.commit()
        self.assertTrue(self._running(b))
        doc = frappe.get_doc("Job Card", c)
        doc.workstation = self.stations[0]
        with self.assertRaises(WorkstationOccupiedError):
            doc.save()

    def test_conflict_link_requires_read_permission(self):
        a, b, _ = self.cards
        self._timer(a)
        with self.assertRaisesRegex(WorkstationOccupiedError, f'/job-card/{a}"'):
            validate_workstation_availability(self.stations[0], b)
        with patch("frappe.has_permission", return_value=False):
            with self.assertRaises(WorkstationOccupiedError) as error:
                validate_workstation_availability(self.stations[0], b)
        self.assertIn(a, str(error.exception))
        self.assertNotIn("href", str(error.exception))
        validate_workstation_availability(None, b)

    def test_start_checks_write_permission_before_occupancy(self):
        a, b, _ = self.cards
        self._timer(a)
        try:
            frappe.set_user("Guest")
            with self.assertRaises(frappe.PermissionError):
                self._timer(b)
        finally:
            frappe.set_user("Administrator")

    def test_legacy_endpoint_accepts_json_and_returns_upstream_result(self):
        a, b, _ = self.cards

        def payload(card):
            return json.dumps({
                "job_card_id": card, "start_time": str(self.start),
                "status": "Work In Progress", "employees": [],
            })

        self.assertIsNone(make_time_log(payload(a)))
        self.assertEqual(len(self._running(a)), 1)
        with self.assertRaises(WorkstationOccupiedError):
            make_time_log(payload(b))

    def test_material_and_dependency_checks_still_run(self):
        from tekson_manufacturing.readiness import material_readiness

        card = self.cards[0]
        with patch("tekson_manufacturing.validation.dependency_engine.DependencyEngine") as dependency:
            dependency.return_value.validate_previous_operation.return_value = frappe._dict(
                can_start=False, reason="Previous operation is pending", previous_jc_name="previous",
            )
            with self.assertRaisesRegex(frappe.ValidationError, "Previous operation is pending"):
                self._timer(card)
            frappe.db.rollback()
            dependency.return_value.validate_previous_operation.return_value.can_start = True
            with patch.object(material_readiness, "MaterialReadinessEngine") as readiness, patch.object(
                material_readiness, "enqueue_inter_department_transfers"
            ) as enqueue:
                readiness.return_value.evaluate_material_readiness.return_value = frappe._dict(
                    is_ready=False, pending_transfers=["example"], shortage_details=[], warehouse=self.warehouse,
                )
                with self.assertRaisesRegex(frappe.ValidationError, "Materials not available"):
                    self._timer(card)
                enqueue.assert_called_once_with(["example"], after_commit=False)

    def _race(self, first, second, *, roll_back_first=False, inconsistent_status=False, reassign=False):
        site = frappe.local.site
        site_path = str(frappe.local.sites_path)
        barrier = Barrier(2, timeout=10)
        attempting_lock = Event()
        original_lock = workstation_availability.lock_workstation

        def observe_lock(workstation):
            attempting_lock.set()
            return original_lock(workstation)

        def start(card, is_first):
            frappe.init(site, sites_path=site_path)
            frappe.connect()
            frappe.set_user("Administrator")
            try:
                # Establish a snapshot on both connections before either commits.
                frappe.db.sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                frappe.get_doc("Job Card", card)
                if is_first:
                    if reassign:
                        frappe.db.set_value("Job Card", card, "workstation", self.stations[1])
                    else:
                        self._timer(card)
                        if inconsistent_status:
                            frappe.db.set_value("Job Card", card, "status", "Open")
                barrier.wait()
                if is_first:
                    if not attempting_lock.wait(10):
                        raise AssertionError("Second connection did not try to acquire the workstation lock")
                    if roll_back_first:
                        frappe.db.rollback()
                        return "rolled back"
                else:
                    with patch.object(workstation_availability, "lock_workstation", observe_lock):
                        self._timer(card)
                frappe.db.commit()
                return "started"
            except WorkstationOccupiedError:
                frappe.db.rollback()
                return "occupied"
            except frappe.ValidationError as error:
                frappe.db.rollback()
                if "Reload the Job Card" in str(error):
                    return "stale"
                raise
            finally:
                frappe.destroy()

        with ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(start, first, True)
            b = pool.submit(start, second, False)
            results = (a.result(timeout=20), b.result(timeout=20))
        frappe.db.rollback()  # Read latest committed state in the assertions.
        return results

    def test_concurrent_starts_use_current_reads(self):
        a, b, _ = self.cards
        snapshot = frappe.db.sql("SHOW VARIABLES LIKE 'innodb_snapshot_isolation'")
        expected = "stale" if snapshot and snapshot[0][1] == "ON" else "occupied"
        self.assertEqual(self._race(a, b, inconsistent_status=True), ("started", expected))
        self.assertEqual(len(self._running(a)), 1)
        self.assertFalse(self._running(b))
        self._blocked(b)  # On a fresh snapshot, show the occupancy message.

    def test_concurrent_starts_cannot_claim_the_same_last_slot(self):
        a, b, _ = self.cards
        self._set_capacity(2)
        self._timer(a)
        frappe.db.commit()
        snapshot = frappe.db.sql("SHOW VARIABLES LIKE 'innodb_snapshot_isolation'")
        expected = "stale" if snapshot and snapshot[0][1] == "ON" else "occupied"
        self.assertEqual(self._race(b, self.extra_card, inconsistent_status=True), ("started", expected))
        self.assertTrue(self._running(a))
        self.assertTrue(self._running(b))
        self.assertFalse(self._running(self.extra_card))
        self._blocked(self.extra_card)

    def test_duplicate_start_does_not_append_a_second_log(self):
        a = self.cards[0]
        self.assertEqual(self._race(a, a), ("started", "stale"))
        self.assertEqual(len(self._running(a)), 1)

    def test_workstation_lock_is_released_on_rollback(self):
        a, b, _ = self.cards
        self.assertEqual(self._race(a, b, roll_back_first=True), ("rolled back", "started"))
        self.assertFalse(self._running(a))
        self.assertEqual(len(self._running(b)), 1)

    def test_concurrent_reassignment_requires_reload(self):
        a = self.cards[0]
        self.assertEqual(self._race(a, a, reassign=True), ("started", "stale"))
        self.assertFalse(self._running(a))
        self._timer(a)
        self.assertEqual(len(self._running(a)), 1)
