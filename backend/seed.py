"""Create fictional sample tickets through our own API (uvicorn must be running)."""
import httpx

API = "http://127.0.0.1:8001"

# title, description, category, email, statuses to move through
SAMPLES = [
    ("Python installation fails", "The installer stops at 40%.",
     "Software Installation", "asha.student@example.com", []),
    ("Cannot reset my password", "The reset page shows an error.",
     "Account Access", "ravi.staff@example.com", ["In Progress"]),
    ("Course videos do not play", "Videos stay blank in the portal.",
     "Learning Portal", "meena.student@example.com", ["In Progress", "Resolved"]),
    ("Printer software crashes", "It closes when I click Print.",
     "Other Software Issues", "john.staff@example.com", []),
]

existing = {t["title"] for t in httpx.get(f"{API}/tickets").raise_for_status().json()}

for title, description, category, email, steps in SAMPLES:
    if title in existing:
        print("Exists: ", title)
        continue
    ticket = httpx.post(f"{API}/tickets", json={
        "title": title, "description": description,
        "category": category, "requester_email": email,
    }).raise_for_status().json()

    for status in steps:
        note = "Cleared the browser cache." if status == "Resolved" else ""
        httpx.patch(f"{API}/tickets/{ticket['id']}/status",
                    json={"status": status, "resolution_note": note}).raise_for_status()
    print("Created:", title)