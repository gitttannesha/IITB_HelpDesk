# Campus Helpdesk

Students and staff report software issues; the support team tracks them to resolution.

React (`:5173`) → FastAPI (`:8001`) → Frappe Helpdesk (`:8000`) → MariaDB

Frappe is the system of record for tickets and history. React talks only to the Python API.

## Requirements
Docker Desktop, Python 3.11, Node.js 22 or later.

## Setup (Windows PowerShell)

### 1. Start Frappe
```powershell
cd frappe
docker compose up -d
docker compose logs -f frappe
```
The first run takes a while. Wait until the server is running, then press Ctrl+C.

Open http://helpdesk.localhost:8000/helpdesk (Administrator / admin, local use only).

### 2. Create API keys
Open http://helpdesk.localhost:8000/app/user/Administrator, go to **Settings → API Access → Generate Keys**, and create `backend/.env`:
```
FRAPPE_URL=http://localhost:8000
FRAPPE_API_KEY=your_key
FRAPPE_API_SECRET=your_secret
```
Never commit this file.

### 3. Start the API
```powershell
cd ..\backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python setup_frappe.py
.venv\Scripts\python -m uvicorn main:app --reload --port 8001
```
API docs: http://localhost:8001/docs

### 4. Start React (new terminal, project root)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

### 5. Sample tickets (optional, new terminal, project root)
```powershell
cd backend
.venv\Scripts\python seed.py
```

To stop Frappe, use `docker compose stop`. Avoid `down` and `down -v`: the site and tickets can be lost.

## Workflow and history
`Open → In Progress → Resolved`. Resolving needs a non-blank note.

- **In Progress setup:** `setup_frappe.py` adds it as an `HD Ticket Status`. It also creates the ticket types (categories), the `Campus Ticket History` DocType and the `campus_change_status` Server Script.
- **Server Scripts** are enabled bench-wide in `frappe/init.sh`.
- **Consistency:** the Server Script locks the ticket, checks the transition, updates the status and inserts the history row in one transaction. If the insert fails, the status change is rolled back.

## Manual checklist
1. Create a ticket in React. It appears first in the list with status Open.
2. Filter by its status and category. It is shown; other filter values hide it.
3. Open it and click **Start progress**.
4. Click **Resolve** with a blank note. It is rejected.
5. Enter a note and resolve. The status is Resolved.
6. Refresh the page and reopen it. Both history entries, timestamps and the note are still there.
7. In the API docs, `PATCH` that ticket to `In Progress`. It returns 409.

## Limitations
No login, email, SLA or public deployment. The list shows at most 100 tickets.

## Versions tested
| Component | Version |
|---|---|
| Frappe | 15.132.1 (`bbf0eab`) |
| Helpdesk | 1.32.0 (`0503116`) |
| Telephony | 0.0.1 |
| MariaDB | 10.8 |
| Node.js | 26.13.1 |
| Python | 3.11.1 |

`frappe/init.sh` follows moving branches, so a fresh install may get newer versions.