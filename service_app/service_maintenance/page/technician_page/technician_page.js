frappe.pages["technician-page"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Technician Page"),
		single_column: true,
	});

	const container = $('<div class="technician-tickets"></div>').appendTo(page.body);

	const load_tickets = () => {
		frappe.db
			.get_list("Service Ticket", {
				filters: {
					assigned_technician: frappe.session.user,
					status: ["in", ["Assigned", "In Progress"]],
				},
				fields: [
					"name",
					"customer",
					"equipment_serial_number",
					"priority",
					"status",
					"sla_due_date",
				],
				order_by: "sla_due_date asc",
				limit: 0,
			})
			.then(render_tickets);
	};

	const render_tickets = (tickets) => {
		container.empty();

		if (!tickets || !tickets.length) {
			container.html(
				`<div class="text-muted text-center p-5">${__("No assigned tickets")}</div>`
			);
			return;
		}

		tickets.forEach((ticket) => container.append(make_ticket_card(ticket)));
	};

	const make_ticket_card = (ticket) => {
		const esc = frappe.utils.escape_html;
		const sla_due = ticket.sla_due_date
			? frappe.datetime.str_to_user(ticket.sla_due_date)
			: __("Not Set");
		const indicator = ticket.status === "Assigned" ? "orange" : "blue";

		const card = $(`
			<div class="frappe-card p-4 mb-4">
				<div class="d-flex justify-content-between align-items-center mb-2">
					<a class="bold" href="/app/service-ticket/${encodeURIComponent(ticket.name)}">
						${esc(ticket.name)}
					</a>
					<span class="indicator-pill ${indicator}">${__(ticket.status)}</span>
				</div>
				<div class="text-muted mb-1">${esc(ticket.customer || "")}</div>
				<div class="text-muted mb-1">${esc(ticket.equipment_serial_number || "")}</div>
				<div class="mb-3">
					<span class="mr-3">${__("Priority")}: ${esc(ticket.priority || "")}</span>
					<span>${__("SLA Due")}: ${esc(sla_due)}</span>
				</div>
				<button class="btn btn-primary btn-block w-100 mb-2 btn-start-visit">
					${__("Start Visit")}
				</button>
				<button class="btn btn-success btn-block w-100 mb-2 btn-complete-visit">
					${__("Complete Visit")}
				</button>
				<button class="btn btn-default btn-block w-100 btn-upload-photos">
					${__("Upload Photos")}
				</button>
			</div>
		`);

		card.find(".btn-start-visit").on("click", () => start_visit(ticket));
		card.find(".btn-complete-visit").on("click", () => complete_visit(ticket));
		card.find(".btn-upload-photos").on("click", () => upload_photos(ticket));

		return card;
	};

	const start_visit = (ticket) => {
		const open_new_visit = () => {
			frappe.new_doc("Service Visit", {
				service_ticket: ticket.name,
				technician: frappe.session.user,
				visit_date: frappe.datetime.get_today(),
				start_time: frappe.datetime.now_time(),
			});
		};

		if (ticket.status === "Assigned") {
			// same whitelisted method the ticket's workflow button calls,
			// so the Assigned -> In Progress transition stays workflow-valid
			frappe
				.xcall("frappe.model.workflow.apply_workflow", {
					doc: { doctype: "Service Ticket", name: ticket.name },
					action: "Start Work",
				})
				.then(open_new_visit);
		} else {
			open_new_visit();
		}
	};

	const complete_visit = (ticket) => {
		frappe.db
			.get_list("Service Visit", {
				filters: {
					service_ticket: ticket.name,
					technician: frappe.session.user,
					docstatus: 0,
				},
				fields: ["name"],
				limit: 1,
			})
			.then((visits) => {
				if (visits && visits.length) {
					frappe.set_route("Form", "Service Visit", visits[0].name);
				} else {
					frappe.msgprint(
						__("No draft Service Visit found for this ticket. Use Start Visit first.")
					);
				}
			});
	};

	const upload_photos = (ticket) => {
		new frappe.ui.FileUploader({
			doctype: "Service Ticket",
			docname: ticket.name,
			allow_multiple: true,
			restrictions: {
				allowed_file_types: ["image/*"],
			},
			on_success() {
				frappe.show_alert({ message: __("Photo uploaded"), indicator: "green" });
			},
		});
	};

	page.set_secondary_action(__("Refresh"), load_tickets);
	wrapper.load_tickets = load_tickets;
};

frappe.pages["technician-page"].on_page_show = function (wrapper) {
	if (wrapper.load_tickets) {
		wrapper.load_tickets();
	}
};
