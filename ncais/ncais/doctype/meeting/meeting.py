# Copyright (c) 2025, Stelden EA Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Meeting(Document):
    def validate(self):
        """Validate that the scheduled end time is after the start time."""
        if self.scheduled_start and self.scheduled_end:
            if self.scheduled_end < self.scheduled_start:
                frappe.throw("Scheduled End must be after Scheduled Start.")

    def before_save(self):
        """Update agenda status when meeting is saved."""
        self._update_agenda_status()

    def before_submit(self):
        """Ensure meeting integrity before submission."""
        agendas = self.agenda or []
        submitted_agendas = self._ensure_all_agendas_submitted(agendas)
        self._ensure_all_expected_decisions_filled(submitted_agendas)

    def _update_agenda_status(self):
        """Update linked agenda statuses based on meeting changes."""
        current_agendas = {row.agenda for row in (self.agenda or []) if row.agenda}
        previous_agendas = set(
            frappe.get_all(
                "Meeting Agenda Item",
                filters={"parent": self.name},
                pluck="agenda",
            )
        )

        removed_agendas = previous_agendas - current_agendas

        # Mark current agendas as Allocated
        for agenda_name in current_agendas:
            self._set_agenda_status(agenda_name, "Allocated")

        # Mark removed agendas as Pending Allocation
        for agenda_name in removed_agendas:
            self._set_agenda_status(agenda_name, "Pending Allocation")

    def _set_agenda_status(self, agenda_name: str, new_status: str) -> None:
        """Set the status of a Meeting Agenda if it differs from the target status."""
        agenda = frappe.get_doc("Meeting Agenda", agenda_name)
        if agenda.status != new_status:
            agenda.status = new_status
            agenda.save(ignore_permissions=True)

    def _ensure_all_agendas_submitted(self, agendas):
        """Ensure all linked agendas are submitted before submitting the meeting."""
        draft_agendas = [a.agenda for a in agendas if a.docstatus == 0]
        if draft_agendas:
            frappe.throw(
                "All agendas for this meeting must be submitted before submitting. "
                f"Draft agendas: {', '.join(draft_agendas)}"
            )
        return [a for a in agendas if a.docstatus == 1]

    def _ensure_all_expected_decisions_filled(self, agendas):
        """Ensure all agendas that expect decisions have corresponding decisions recorded."""
        expected_agendas = [a.agenda for a in agendas if a.decision_expected]
        recorded_decisions = {d.agenda for d in (self.decisions or []) if d.decision}

        missing_decisions = [a for a in expected_agendas if a not in recorded_decisions]
        if missing_decisions:
            frappe.throw(
                "Please fill in all expected decisions before submitting. "
                f"Missing decisions for agendas: {', '.join(missing_decisions)}"
            )
