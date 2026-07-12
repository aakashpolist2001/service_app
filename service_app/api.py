# Copyright (c) 2026, Aakash and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import nowtime

ACTIVE_STATUSES = ("Open", "Assigned", "In Progress")


@frappe.whitelist(methods=["GET"])
def open_tickets():
	"""Return all active Service Tickets (Open, Assigned, In Progress)."""
	return frappe.get_list(
		"Service Ticket",
		filters={"status": ("in", ACTIVE_STATUSES)},
		fields=[
			"name",
			"customer",
			"equipment_serial_number",
			"priority",
			"status",
			"sla_due_date",
			"assigned_technician",
		],
		order_by="sla_due_date asc",
	)


@frappe.whitelist(methods=["POST"])
def complete_visit(service_ticket=None, end_time=None, resolution_notes=None):
	"""Submit the most recent draft Service Visit of the given Service Ticket.

	Submitting runs the existing Service Visit automation (duration
	calculation, ticket resolution, contract decrement, timeline comment).
	"""
	if not service_ticket:
		frappe.throw(_("service_ticket is required"))

	drafts = frappe.get_all(
		"Service Visit",
		filters={"service_ticket": service_ticket, "docstatus": 0},
		pluck="name",
	)
	if not drafts:
		frappe.throw(
			_("No draft Service Visit found for Service Ticket {0}").format(service_ticket),
			frappe.DoesNotExistError,
		)
	if len(drafts) > 1:
		frappe.throw(
			_(
				"Multiple draft Service Visits exist for Service Ticket {0}. Please complete the correct visit manually."
			).format(service_ticket)
		)

	visit = frappe.get_doc("Service Visit", drafts[0])

	if end_time:
		visit.end_time = end_time
	elif not visit.end_time:
		visit.end_time = nowtime()

	if resolution_notes:
		visit.resolution_notes = resolution_notes

	visit.submit()

	return {
		"service_visit": visit.name,
		"service_ticket": visit.service_ticket,
		"visit_duration": visit.visit_duration,
	}
