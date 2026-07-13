/**
 * Ensure status is fetched and coloured for Maintainance list views.
 * Core indicator.js now prefers doc.status over "Submitted"; this keeps add_fields loaded.
 */
frappe.listview_settings["Request Form"] = Object.assign(
	frappe.listview_settings["Request Form"] || {},
	{
		add_fields: ["status", "docstatus"],
		has_indicator_for_draft: 1,
		has_indicator_for_cancelled: 1,
	}
);

frappe.listview_settings["Machine Parts Issuance"] = Object.assign(
	frappe.listview_settings["Machine Parts Issuance"] || {},
	{
		add_fields: ["status", "docstatus"],
	}
);

frappe.listview_settings["General Item Issuance"] = Object.assign(
	frappe.listview_settings["General Item Issuance"] || {},
	{
		add_fields: ["status", "docstatus"],
	}
);
