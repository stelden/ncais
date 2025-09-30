// Copyright (c) 2025, Stelden EA Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Service Board Member", {
	validate: function (frm) {
		// Validate Start Date and End Date
		if (frm.doc.start_date && frm.doc.end_date) {
			if (frm.doc.end_date < frm.doc.start_date) {
				frappe.throw(__("End Date cannot be earlier than Start Date."));
			}
		}
	},
});
