"""Sets up Frappe for this project. Safe to run more than once."""
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

client = httpx.Client(
    base_url=os.environ["FRAPPE_URL"],
    headers={
        "Authorization": f"token {os.environ['FRAPPE_API_KEY']}:{os.environ['FRAPPE_API_SECRET']}"
    },
    timeout=60,
)


def ensure(doctype: str, name: str, data: dict):
    """Create a record only if it does not exist yet."""
    found = client.get(f"/api/resource/{doctype}/{name}")
    if found.status_code == 200:
        print(f"Exists:  {doctype} - {name}")
        return
    if found.status_code != 404:
        found.raise_for_status()
    created = client.post(f"/api/resource/{doctype}", json=data)
    if created.is_error:
        raise SystemExit(f"Failed:  {doctype} - {name}\n{created.text[:800]}")
    print(f"Created: {doctype} - {name}")


ensure("HD Ticket Status", "In Progress", {"label_agent": "In Progress", "category": "Open"})

for category in [
    "Software Installation",
    "Account Access",
    "Learning Portal",
    "Other Software Issues",
]:
    ensure("HD Ticket Type", category, {"name": category, "__newname": category})


def field(fieldname: str, label: str, fieldtype: str, **extra):
    return {"fieldname": fieldname, "label": label, "fieldtype": fieldtype, "in_list_view": 1, **extra}


# One row per status change made through this application
ensure(
    "DocType",
    "Campus Ticket History",
    {
        "name": "Campus Ticket History",
        "module": "Helpdesk",
        "custom": 1,
        "autoname": "hash",
        "fields": [
            field("ticket", "Ticket", "Link", options="HD Ticket", reqd=1),
            field("from_status", "From Status", "Data", reqd=1),
            field("to_status", "To Status", "Data", reqd=1),
            field("resolution_note", "Resolution Note", "Small Text"),
            field("changed_at", "Changed At", "Datetime", reqd=1),
        ],
        "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1}],
    },
)

# Runs inside Frappe: status change + history row in one transaction
STATUS_SCRIPT = """
ticket_id = frappe.form_dict.get("ticket_id")
new_status = frappe.form_dict.get("new_status")
note = (frappe.form_dict.get("resolution_note") or "").strip()

# Lock the ticket so two people cannot change it at the same time
ticket = frappe.get_doc("HD Ticket", ticket_id, for_update=True)
ticket.check_permission("write")
old_status = ticket.status

allowed = {"Open": "In Progress", "In Progress": "Resolved"}
if allowed.get(old_status) != new_status:
    frappe.throw("Invalid status change: " + old_status + " to " + str(new_status))
if new_status == "Resolved" and not note:
    frappe.throw("Resolution note is required")

ticket.status = new_status
ticket.save()

frappe.get_doc({
    "doctype": "Campus Ticket History",
    "ticket": ticket.name,
    "from_status": old_status,
    "to_status": "new_status",
    "resolution_note": note,
    "changed_at": frappe.utils.now_datetime(),
}).insert()

frappe.response["message"] = {"status": new_status}
"""

script = {"script_type": "API", "api_method": "campus_change_status", "script": STATUS_SCRIPT}
ensure("Server Script", "campus_change_status", {"__newname": "campus_change_status", **script})
# Also update it, so later edits to STATUS_SCRIPT reach Frappe
client.put("/api/resource/Server Script/campus_change_status", json=script).raise_for_status()
print("Updated: status script")