"""Expose DB status columns in DocType meta and restore workspace Count Filters.

Request Form / Machine Parts Issuance / General Item Issuance store `status` in
the DB but had no DocField/Custom Field, so workspace filters failed with
"Field not permitted in query: status" and were cleared to docstatus-only.
"""

from __future__ import annotations

import json

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_field

STATUS_OPTIONS = "\n".join(
	[
		"",
		"Draft",
		"Pending",
		"Initialize",
		"In Progress",
		"Received",
		"Completed",
		"Closed",
		"Stopped",
		"Cancelled",
	]
)

OPEN_STATUSES = ["Draft", "Pending", "Initialize", "In Progress"]

DOCTYPE_STATUS_FIELDS = {
	"Request Form": {
		"insert_after": "request_by",
		"open_statuses": OPEN_STATUSES,
	},
	"Machine Parts Issuance": {
		"insert_after": "user",
		"open_statuses": ["In Progress", "Draft", "Pending"],
	},
	"General Item Issuance": {
		"insert_after": "user",
		"open_statuses": ["In Progress", "Draft", "Pending"],
	},
}


def ensure_status_custom_field(doctype: str, insert_after: str | None = None) -> bool:
	if frappe.db.exists("Custom Field", {"dt": doctype, "fieldname": "status"}):
		return False
	if frappe.get_meta(doctype).has_field("status"):
		return False

	create_custom_field(
		doctype,
		{
			"fieldname": "status",
			"label": "Status",
			"fieldtype": "Select",
			"options": STATUS_OPTIONS,
			"insert_after": insert_after,
			"in_list_view": 1,
			"in_standard_filter": 1,
		},
		ignore_validate=True,
	)
	return True


def shortcut_filter(doctype: str, statuses: list[str]) -> str:
	return json.dumps(
		[
			[doctype, "status", "in", statuses, False],
			[doctype, "docstatus", "!=", 2, False],
		]
	)


def fix_maintainance_shortcut_filters() -> list[str]:
	if not frappe.db.exists("Workspace", "Maintainance Addon"):
		return []

	ws = frappe.get_doc("Workspace", "Maintainance Addon")
	changed = []
	for row in ws.shortcuts:
		cfg = DOCTYPE_STATUS_FIELDS.get(row.link_to)
		if not cfg or row.type != "DocType":
			continue
		new_filter = shortcut_filter(row.link_to, cfg["open_statuses"])
		if row.stats_filter != new_filter:
			row.stats_filter = new_filter
			changed.append(row.label)

	if changed:
		ws.flags.ignore_links = True
		ws.save(ignore_permissions=True)

	return changed


def execute():
	created = []
	for doctype, cfg in DOCTYPE_STATUS_FIELDS.items():
		if not frappe.db.exists("DocType", doctype):
			continue
		if ensure_status_custom_field(doctype, cfg.get("insert_after")):
			created.append(doctype)

	changed = fix_maintainance_shortcut_filters()
	frappe.clear_cache()
	frappe.db.commit()
	return {"status_fields_created": created, "shortcuts_updated": changed}
