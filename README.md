# Service Maintenance System

A custom [Frappe](https://frappeframework.com) v15 / [ERPNext](https://erpnext.com) application for managing service tickets, technician visits, and maintenance contracts — built as an ERPNext Developer Assignment.

## Requirements

- Frappe Framework v15
- ERPNext v15 (provides the Customer and Contact masters)
- A working [bench](https://github.com/frappe/bench) setup

## Installation

```bash
cd $PATH_TO_YOUR_BENCH

bench get-app https://github.com/aakashpolist2001/service_app.git --branch develop
bench --site <your-site> install-app service_app
bench --site <your-site> migrate
bench --site <your-site> enable-scheduler
```

`bench migrate` syncs all DocTypes, the workflow, roles, dashboard, reports, notifications, and the technician page automatically (module files + fixtures). The scheduler is required only for the daily "Contract Expiring in 30 Days" notification.

## Features

### 1. Custom DocTypes (module: Service Maintenance)

| DocType | Purpose |
|---|---|
| **Service Ticket** | Complaint with customer, priority, workflow-driven status, assigned technician, and SLA fields |
| **Service Visit** | Submittable record of a technician visit with times, resolution notes, and parts used |
| **Service Contract** | Customer contract with free-visit allowance and remaining visits |
| **Parts Used** | Child table of Service Visit (part name, quantity) |

### 2. Workflow (Service Ticket)

```
Open → Assigned → In Progress → Resolved → Closed
Open → Cancelled
```

The workflow drives the ticket's existing `status` field.

| Action | From → To | Allowed Roles |
|---|---|---|
| Assign | Open → Assigned | Service Manager, Customer Support |
| Start Work | Assigned → In Progress | Technician, Service Manager |
| Resolve | In Progress → Resolved | Technician, Service Manager |
| Close | Resolved → Closed | Service Manager |
| Cancel | Open → Cancelled | Service Manager, Customer Support |

### 3. Service Visit Automation (on submit)

- Validates and stores **Visit Duration** (End Time − Start Time)
- Sets the linked Service Ticket to **Resolved** through the workflow-validated ORM save
- Decrements **Remaining Visits** on the customer's valid Service Contract (Visit → Ticket → Customer → Contract)
- Adds a timeline comment on the Service Ticket

### 4. SLA Tracking (Service Ticket)

| Priority | SLA |
|---|---|
| High | 4 hours |
| Medium | 24 hours |
| Low | 72 hours |

- **SLA Due Date** — calculated from creation time + priority (read-only, recalculates if priority changes)
- **Response Time** — stamped when the ticket first becomes Assigned
- **Resolution Time** — stamped when the ticket first becomes Resolved
- **SLA Breached** — checked when resolution (or the current time, while unresolved) passes the due date

### 5. Technician Dashboard

Desk → **Technician Dashboard**: number cards for Open Tickets, Tickets Assigned Today, SLA Breached Tickets, Closed Tickets This Month, plus charts for Tickets by Status and Closed Tickets This Month.

### 6. Technician Page (mobile-friendly)

Desk → `/app/technician-page`: a single-column, touch-friendly page listing the logged-in technician's active tickets with **Start Visit** (applies Start Work and opens a pre-filled Service Visit), **Complete Visit** (opens the draft visit for submission), and **Upload Photos** (attaches images to the ticket).

### 7. Reports

- **Technician Performance Report** — per technician: tickets assigned, resolved, SLA breached, average response and resolution times
- **Customer Service Report** — per customer: ticket counts, SLA breaches, average resolution time, remaining contract visits

Both support From/To Date filters (on ticket creation) plus a Technician/Customer filter.

### 8. REST APIs

Authentication: standard Frappe session or token (`Authorization: token <api_key>:<api_secret>`).

**GET** `/api/method/service_app.api.open_tickets` — all active tickets (Open, Assigned, In Progress); respects the caller's permissions, so technicians receive only their own tickets.

```bash
curl -s "https://<site>/api/method/service_app.api.open_tickets" \
  -H "Authorization: token <api_key>:<api_secret>"
```

**POST** `/api/method/service_app.api.complete_visit` — submits the draft Service Visit of a ticket, running the full visit automation. Parameters: `service_ticket` (required), `end_time` (optional, defaults to now), `resolution_notes` (optional). Errors: 404 if no draft visit exists, validation error if multiple drafts exist.

```bash
curl -s -X POST "https://<site>/api/method/service_app.api.complete_visit" \
  -H "Authorization: token <api_key>:<api_secret>" \
  -d "service_ticket=<ticket-name>&resolution_notes=Replaced faulty part"
```

### 9. Notifications (System Notifications)

| Notification | Trigger | Recipient |
|---|---|---|
| Ticket Assigned | Status becomes Assigned | Assigned Technician |
| SLA Breach Warning | SLA Breached flag set | Assigned Technician |
| Ticket Resolved | Status becomes Resolved | Assigned Technician |
| Contract Expiring in 30 Days | 30 days before contract End Date (daily job) | System Managers |

### 10. Roles & Permissions

| Role | Service Ticket | Service Visit | Service Contract |
|---|---|---|---|
| **Customer Support** | read, write, create, report | read | read |
| **Service Manager** | read, write, create, delete, report | read, write, create, submit, cancel | read, write, create |
| **Technician** | read, write — **only tickets assigned to them** | read, write, create, submit, cancel | — |
| **System Manager** (Admin) | full | full | full |

The technician restriction is enforced server-side (`permission_query_conditions` + `has_permission`), so it applies to list views, link fields, direct form access, and the REST APIs.

## Screenshots

_Add screenshots under `docs/screenshots/` and reference them here, e.g.:_

- Technician Dashboard
- Technician Page (mobile view)
- Service Ticket with workflow actions
- Technician Performance Report

## Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/service_app
pre-commit install
```

## License

MIT
