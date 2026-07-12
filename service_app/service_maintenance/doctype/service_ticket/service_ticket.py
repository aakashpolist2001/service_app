# Copyright (c) 2026, Aakash and contributors
# For license information, please see license.txt

from datetime import timedelta

from frappe.model.document import Document
from frappe.utils import add_to_date, get_datetime, now_datetime, time_diff_in_seconds

SLA_HOURS = {"High": 4, "Medium": 24, "Low": 72}


class ServiceTicket(Document):
	def validate(self):
		self.set_sla_due_date()
		self.set_response_time()
		self.set_resolution_time()
		self.set_sla_breached()

	def get_creation_time(self):
		# creation is not yet stamped on a document that is still being inserted
		return get_datetime(self.creation) if self.creation else now_datetime()

	def set_sla_due_date(self):
		if not self.priority:
			return

		self.sla_due_date = add_to_date(self.get_creation_time(), hours=SLA_HOURS[self.priority])

	def set_response_time(self):
		if self.status == "Assigned" and not self.response_time:
			self.response_time = time_diff_in_seconds(now_datetime(), self.get_creation_time())

	def set_resolution_time(self):
		if self.status == "Resolved" and not self.resolution_time:
			self.resolution_time = time_diff_in_seconds(now_datetime(), self.get_creation_time())

	def set_sla_breached(self):
		if not self.sla_due_date:
			return

		if self.resolution_time:
			# resolved: compare the moment of resolution, so the verdict is final
			reference_time = self.get_creation_time() + timedelta(seconds=self.resolution_time)
		else:
			reference_time = now_datetime()

		self.sla_breached = 1 if reference_time > get_datetime(self.sla_due_date) else 0
