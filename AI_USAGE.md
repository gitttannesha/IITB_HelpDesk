# AI usage

## 1. Programming: redesigning the React interface

**Representative prompt:** "if i click the box ... instead of appearing the whole description somewhere else can u make it as a dropdown..?"

**Accepted:** the AI's colour palette, navbar, card layout and status colours, shown to me as a design sample before any code.

**Changed (my judgment):**
- I questioned whether words like "ticket" made sense to a user. The labels became "Report a problem", "Submit report" and "All requests".
- I asked for details to open as a dropdown under each request instead of in a separate panel.
- I chose the simpler option and had the "How it works" navbar link removed.

**Rejected:** splitting the page into three tabs. I kept the single page.

**Verified:** in the browser, submitted a report, opened the dropdown and changed a request's status.

**Where:** `frontend/src/App.jsx`, `TicketDetail.jsx`, `CreateTicket.jsx`, `index.css`.

## 2.Diagnosing the Frappe setup

**Representative prompt:** Frappe setup fails with `tabSingles doesn't exist`, and resetting again has not helped. Find the actual cause instead of repeating the reset.

**Problem:** setup failed with `tabSingles doesn't exist`, and repeated resets did not help.

**Changed (my judgment):** I challenged the reset-and-retry approach, which led to looking for the cause.

**Accepted:** the `skip-ssl` client setting.

**Verified:** login and Helpdesk loaded.

**Where:** `frappe/init.sh`.