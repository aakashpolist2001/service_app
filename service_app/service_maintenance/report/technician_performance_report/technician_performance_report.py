# Copyright (c) 2026, Aakash and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import add_days


def execute(filters=None):
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{
			"fieldname": "technician",
			"label": _("Technician"),
			"fieldtype": "Link",
			"options": "User",
			"width": 200,
		},
		{
			"fieldname": "total_tickets",
			"label": _("Total Tickets Assigned"),
			"fieldtype": "Int",
			"width": 170,
		},
		{
			"fieldname": "resolved_tickets",
			"label": _("Resolved Tickets"),
			"fieldtype": "Int",
			"width": 140,
		},
		{
			"fieldname": "sla_breached_tickets",
			"label": _("SLA Breached Tickets"),
			"fieldtype": "Int",
			"width": 160,
		},
		{
			"fieldname": "avg_response_time",
			"label": _("Average Response Time"),
			"fieldtype": "Duration",
			"width": 180,
		},
		{
			"fieldname": "avg_resolution_time",
			"label": _("Average Resolution Time"),
			"fieldtype": "Duration",
			"width": 180,
		},
	]


def get_data(filters):
	tickets = frappe.get_all(
		"Service Ticket",
		filters=get_ticket_filters(filters),
		fields=["assigned_technician", "status", "sla_breached", "response_time", "resolution_time"],
	)

	grouped = {}
	for ticket in tickets:
		row = grouped.setdefault(
			ticket.assigned_technician,
			{
				"technician": ticket.assigned_technician,
				"total_tickets": 0,
				"resolved_tickets": 0,
				"sla_breached_tickets": 0,
				"response_times": [],
				"resolution_times": [],
			},
		)
		row["total_tickets"] += 1
		if ticket.status in ("Resolved", "Closed"):
			row["resolved_tickets"] += 1
		if ticket.sla_breached:
			row["sla_breached_tickets"] += 1
		if ticket.response_time:
			row["response_times"].append(ticket.response_time)
		if ticket.resolution_time:
			row["resolution_times"].append(ticket.resolution_time)

	data = []
	for row in grouped.values():
		row["avg_response_time"] = average(row.pop("response_times"))
		row["avg_resolution_time"] = average(row.pop("resolution_times"))
		data.append(row)

	return sorted(data, key=lambda row: row["technician"])


def get_ticket_filters(filters):
	filters = filters or {}
	ticket_filters = [["assigned_technician", "is", "set"]]

	if filters.get("technician"):
		ticket_filters.append(["assigned_technician", "=", filters["technician"]])
	if filters.get("from_date"):
		ticket_filters.append(["creation", ">=", filters["from_date"]])
	if filters.get("to_date"):
		ticket_filters.append(["creation", "<", add_days(filters["to_date"], 1)])

	return ticket_filters


def average(values):
	return sum(values) / len(values) if values else None
