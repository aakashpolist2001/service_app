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
			"fieldname": "customer",
			"label": _("Customer"),
			"fieldtype": "Link",
			"options": "Customer",
			"width": 200,
		},
		{
			"fieldname": "total_tickets",
			"label": _("Total Tickets"),
			"fieldtype": "Int",
			"width": 120,
		},
		{
			"fieldname": "active_tickets",
			"label": _("Active Tickets"),
			"fieldtype": "Int",
			"width": 120,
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
			"fieldname": "avg_resolution_time",
			"label": _("Average Resolution Time"),
			"fieldtype": "Duration",
			"width": 180,
		},
		{
			"fieldname": "remaining_contract_visits",
			"label": _("Remaining Contract Visits"),
			"fieldtype": "Int",
			"width": 180,
		},
	]


def get_data(filters):
	tickets = frappe.get_all(
		"Service Ticket",
		filters=get_ticket_filters(filters),
		fields=["customer", "status", "sla_breached", "resolution_time"],
	)

	grouped = {}
	for ticket in tickets:
		row = grouped.setdefault(
			ticket.customer,
			{
				"customer": ticket.customer,
				"total_tickets": 0,
				"active_tickets": 0,
				"resolved_tickets": 0,
				"sla_breached_tickets": 0,
				"remaining_contract_visits": 0,
				"resolution_times": [],
			},
		)
		row["total_tickets"] += 1
		if ticket.status in ("Open", "Assigned", "In Progress"):
			row["active_tickets"] += 1
		if ticket.status in ("Resolved", "Closed"):
			row["resolved_tickets"] += 1
		if ticket.sla_breached:
			row["sla_breached_tickets"] += 1
		if ticket.resolution_time:
			row["resolution_times"].append(ticket.resolution_time)

	set_remaining_contract_visits(grouped)

	data = []
	for row in grouped.values():
		row["avg_resolution_time"] = average(row.pop("resolution_times"))
		data.append(row)

	return sorted(data, key=lambda row: row["customer"])


def set_remaining_contract_visits(grouped):
	if not grouped:
		return

	contracts = frappe.get_all(
		"Service Contract",
		filters=[["customer", "in", list(grouped)]],
		fields=["customer", "remaining_visits"],
	)
	for contract in contracts:
		grouped[contract.customer]["remaining_contract_visits"] += contract.remaining_visits or 0


def get_ticket_filters(filters):
	filters = filters or {}
	ticket_filters = [["customer", "is", "set"]]

	if filters.get("customer"):
		ticket_filters.append(["customer", "=", filters["customer"]])
	if filters.get("from_date"):
		ticket_filters.append(["creation", ">=", filters["from_date"]])
	if filters.get("to_date"):
		ticket_filters.append(["creation", "<", add_days(filters["to_date"], 1)])

	return ticket_filters


def average(values):
	return sum(values) / len(values) if values else None
