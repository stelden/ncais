// Copyright (c) 2025, Stelden EA Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Meeting Agenda", {
	refresh(frm) {
		frm.set_query("raised_by", () => {
			return {
				filters: {
					status: "Active",
				},
			};
		});
	},
});
