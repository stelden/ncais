# Copyright (c) 2025, Stelden EA Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MeetingAgenda(Document):
    def after_insert(self):
        self.sync_issue()

    def on_update(self):
        self.sync_issue()

    def sync_issue(self):
        """Create or update Issue linked to this Meeting Agenda"""

        if self.issue:
            # Update existing issue
            issue = frappe.get_doc("Issue", self.issue)
            issue.subject = self.subject
            issue.description = self.description or ""
            issue.priority = self.priority or "Medium"

            # Optional: sync status
            if self.status == "Discussed":
                issue.status = "Closed"
            elif self.status in ["Pending Allocation", "Allocated"]:
                issue.status = "Open"

            issue.save(ignore_permissions=True)

        else:
            # Create new issue if not linked
            issue = frappe.get_doc({
                "doctype": "Issue",
                "subject": self.subject,
                "description": self.description or "",
                "raised_by": self.raised_by,
                "priority": self.priority or "Medium",
                "status": "Open"
            })
            issue.insert(ignore_permissions=True)

            # Link back to Meeting Agenda
            self.db_set("issue", issue.name)
