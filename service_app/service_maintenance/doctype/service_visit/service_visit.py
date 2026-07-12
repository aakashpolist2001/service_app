# Copyright (c) 2026, Aakash and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_timedelta, nowdate


class ServiceVisit(Document):
	def on_submit(self):
		self.set_visit_duration()

		if not self.service_ticket:
			return

		ticket = frappe.get_doc("Service Ticket", self.service_ticket)
		self.update_ticket_status(ticket)
		self.update_service_contract(ticket)
		self.add_ticket_timeline_entry(ticket)

	def set_visit_duration(self):
		if not (self.start_time and self.end_time):
			return

		duration = (get_timedelta(self.end_time) - get_timedelta(self.start_time)).total_seconds()
		if duration < 0:
			frappe.throw(_("End Time cannot be earlier than Start Time"))

		self.db_set("visit_duration", duration)

	def update_ticket_status(self, ticket):
		ticket.status = "Resolved"
		# ignore_permissions skips only the write-permission check; workflow
		# transition validity is still enforced by validate_workflow() on save,
		# so the ticket can only reach "Resolved" through a valid transition.
		ticket.save(ignore_permissions=True)

	def update_service_contract(self, ticket):
		if not ticket.customer:
			return

		reference_date = self.visit_date or nowdate()
		contract_name = frappe.db.get_value(
			"Service Contract",
			{
				"customer": ticket.customer,
				"start_date": ("<=", reference_date),
				"end_date": (">=", reference_date),
				"remaining_visits": (">", 0),
			},
			"name",
		)
		if not contract_name:
			return

		contract = frappe.get_doc("Service Contract", contract_name)
		contract.remaining_visits -= 1
		contract.save(ignore_permissions=True)

	def add_ticket_timeline_entry(self, ticket):
		ticket.add_comment("Comment", _("Service Visit {0} has been completed.").format(self.name))
