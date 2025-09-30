// Copyright (c) 2025, Stelden EA Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Meeting", {
	refresh(frm) {
		set_active_member_queries(frm);
		set_attendee_filter(frm);
		set_agenda_filter(frm);
		set_decision_agenda_filter(frm);
		set_actions_filter(frm);
	},

	validate(frm) {
		validate_schedule(frm);
	},
});

// Restrict organizer & secretary fields to active members only
function set_active_member_queries(frm) {
	["organizer", "secretary"].forEach((field) => {
		frm.set_query(field, () => ({
			filters: { status: "Active" },
		}));
	});
}

// Prevent duplicate attendees and allow only active members
function set_attendee_filter(frm) {
	frm.fields_dict["attendees"].grid.get_field("service_board_member").get_query = () => {
		let existing = (frm.doc.attendees || []).map((row) => row.service_board_member);
		return {
			filters: {
				status: "Active",
				name: ["not in", existing],
			},
		};
	};
}

// Prevent duplicate agenda and allow only unallocated agendas
function set_agenda_filter(frm) {
	frm.fields_dict["agenda"].grid.get_field("agenda").get_query = () => {
		let existing = (frm.doc.agenda || []).map((row) => row.agenda);
		return {
			filters: {
				status: "Pending Allocation",
				name: ["not in", existing],
			},
		};
	};
}

// Filter Agendas that are in Meeting's agenda child table AND expect decision
function set_decision_agenda_filter(frm) {
	frm.fields_dict["decisions"].grid.get_field("agenda").get_query = () => {
		// collect only valid agenda IDs from Meeting.agenda child table
		let agendas = (frm.doc.agenda || []).map((row) => row.agenda).filter((a) => a);

		return {
			filters: {
				name: ["in", agendas],
				decision_expected: 1,
			},
		};
	};
}

// Filter Agendas that are in Meeting's agenda child table
function set_actions_filter(frm) {
	frm.fields_dict["actions"].grid.get_field("agenda").get_query = () => {
		// collect only valid agenda IDs from Meeting.agenda child table
		let agendas = (frm.doc.agenda || []).map((row) => row.agenda).filter((a) => a);

		return {
			filters: {
				name: ["in", agendas],
			},
		};
	};
}

// Validate start/end schedule
function validate_schedule(frm) {
	if (frm.doc.scheduled_start && frm.doc.scheduled_end) {
		if (frm.doc.scheduled_end < frm.doc.scheduled_start) {
			frappe.throw(__("Scheduled End must be after Scheduled Start"));
		}
	}
}
