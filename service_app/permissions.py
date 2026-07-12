# Copyright (c) 2026, Aakash and contributors
# For license information, please see license.txt

import frappe

UNRESTRICTED_ROLES = {"System Manager", "Service Manager", "Customer Support"}


def is_restricted_technician(user):
	"""A user is restricted only if Technician is their sole service role."""
	roles = set(frappe.get_roles(user))
	return "Technician" in roles and not roles & UNRESTRICTED_ROLES


def get_permission_query_conditions(user=None):
	user = user or frappe.session.user
	if user == "Administrator" or not is_restricted_technician(user):
		return None

	return f"`tabService Ticket`.`assigned_technician` = {frappe.db.escape(user)}"


def has_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	if user == "Administrator" or not is_restricted_technician(user):
		return True

	return doc.assigned_technician == user
