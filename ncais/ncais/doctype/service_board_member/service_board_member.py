# Copyright (c) 2025, Stelden EA Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ServiceBoardMember(Document):
    def validate(self):
        """Validate that the end date is not earlier than the start date."""
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                frappe.throw("End Date cannot be earlier than Start Date.")
