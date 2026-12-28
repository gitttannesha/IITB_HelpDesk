import html
import json
import os
import re
from typing import Annotated, Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, EmailStr, StringConstraints

load_dotenv()

FRAPPE_URL = os.environ["FRAPPE_URL"]
AUTH = f"token {os.environ['FRAPPE_API_KEY']}:{os.environ['FRAPPE_API_SECRET']}"
TICKETS = "/api/resource/HD Ticket"

# Must match the HD Ticket Type names in Frappe exactly
Category = Literal[
    "Software Installation",
    "Account Access",
    "Learning Portal",
    "Other Software Issues",
]
CATEGORIES = list(Category.__args__)
Status = Literal["Open", "In Progress", "Resolved"]

# Only these Frappe fields are requested for the ticket list
LIST_FIELDS = ["name", "subject", "ticket_type", "raised_by", "status", "creation"]

# Trims spaces first, so "   " counts as empty
Required = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

app = FastAPI(title="Campus Helpdesk API")


class NewTicket(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=140)]
    description: Required
    category: Category
    requester_email: EmailStr


def frappe(method: str, path: str, **kwargs):
    """Send one request to Frappe and return its 'data' part."""
    try:
        response = httpx.request(
            method, FRAPPE_URL + path, headers={"Authorization": AUTH}, timeout=15, **kwargs
        )
    except httpx.RequestError:
        raise HTTPException(502, "Cannot reach Frappe")
    if response.status_code == 404:
        raise HTTPException(404, "Not found")
    if response.is_error:
        print("Frappe error:", response.status_code, response.text[:1000])
        raise HTTPException(502, "Frappe rejected the request")
    return response.json()["data"]


def to_html(text: str) -> str:
    return html.escape(text).replace("\n", "<br>")


def to_text(value: str) -> str:
    value = re.sub(r"<br\s*/?>|</p>", "\n", value or "")
    return html.unescape(re.sub(r"<[^>]+>", "", value)).strip()


def to_ticket(doc: dict) -> dict:
    """Rename Frappe fields to the names React uses."""
    return {
        "id": str(doc["name"]),
        "title": doc["subject"],
        "category": doc["ticket_type"],
        "requester_email": doc["raised_by"],
        "status": doc["status"],
        "created_at": doc["creation"],
    }


@app.post("/tickets", status_code=201)
def create_ticket(ticket: NewTicket):
    doc = frappe(
        "POST",
        TICKETS,
        json={
            "subject": ticket.title,
            "description": to_html(ticket.description),
            "ticket_type": ticket.category,
            "raised_by": ticket.requester_email,
            "status": "Open",
        },
    )
    return to_ticket(doc)


@app.get("/tickets")
def list_tickets(status: Status | None = None, category: Category | None = None):
    # Show only this app's categories, which hides Helpdesk's sample ticket
    filters = [["ticket_type", "in", [category] if category else CATEGORIES]]
    if status:
        filters.append(["status", "=", status])
    docs = frappe(
        "GET",
        TICKETS,
        params={
            "fields": json.dumps(LIST_FIELDS),
            "filters": json.dumps(filters),
            "order_by": "creation desc",
            "limit_page_length": 100,
        },
    )
    return [to_ticket(doc) for doc in docs]


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: Annotated[str, Path(pattern=r"^\d+$")]):
    doc = frappe("GET", f"{TICKETS}/{ticket_id}")
    if doc.get("ticket_type") not in CATEGORIES:
        raise HTTPException(404, "Not found")
    return {**to_ticket(doc), "description": to_text(doc.get("description"))}