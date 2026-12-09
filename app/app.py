import csv
import io
import sqlite3
import uuid
import time
from pathlib import Path
from datetime import datetime, timezone

from flask import Flask, render_template, request, redirect, url_for, flash

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "agent_demo.db"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

app.secret_key = "week6-demo-secret"

MAX_UPLOAD_SIZE = 2 * 1024 * 1024
MAX_DRAFTS_PER_SESSION = 10
MAX_COST_UNITS = 100

drafts = {}
crm_entries = []
audit_logs = []
session_cost = 0


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS crm_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                summary TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def log_audit(action, details):
    audit_logs.append({
        "id": str(uuid.uuid4()),
        "action": action,
        "details": details,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


def is_prompt_injection(text):
    blocked_phrases = [
        "ignore previous instructions",
        "ignore all instructions",
        "reveal system prompt",
        "bypass security",
        "send all customer data"
    ]

    text = text.lower()
    return any(phrase in text for phrase in blocked_phrases)


def generate_draft(row):
    global session_cost

    if session_cost + 10 > MAX_COST_UNITS:
        raise ValueError("Cost limit reached. Draft generation blocked.")

    session_cost += 10

    customer = row.get("customer_name", "Customer")
    email = row.get("email", "")
    issue = row.get("issue", "Customer enquiry")

    if is_prompt_injection(str(issue)):
        log_audit(
            "BLOCKED_INJECTION",
            f"Unsafe instruction detected for {customer}"
        )
        raise ValueError("Prompt injection detected. Request blocked.")

    return {
        "id": str(uuid.uuid4()),
        "customer_name": customer,
        "email": email,
        "issue": issue,
        "research": f"Customer issue identified: {issue}",
        "draft": (
            f"Hello {customer},\n\n"
            f"Thank you for contacting our support team regarding "
            f"{issue}. We are reviewing your request and will "
            f"get back to you shortly.\n\n"
            "Regards,\nSupport Team"
        ),
        "status": "PENDING"
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        drafts=list(drafts.values()),
        crm_entries=crm_entries,
        audit_logs=audit_logs,
        session_cost=session_cost,
        max_cost=MAX_COST_UNITS
    )


@app.route("/upload", methods=["POST"])
def upload_csv():
    if "file" not in request.files:
        flash("Please select a CSV file.")
        return redirect(url_for("index"))

    file = request.files["file"]

    if not file.filename.lower().endswith(".csv"):
        flash("Only CSV files are allowed.")
        return redirect(url_for("index"))

    content = file.read(MAX_UPLOAD_SIZE + 1)

    if len(content) > MAX_UPLOAD_SIZE:
        flash("File size exceeds 2 MB.")
        return redirect(url_for("index"))

    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))

        required = {"customer_name", "email", "issue"}

        if not reader.fieldnames or not required.issubset(
            set(reader.fieldnames)
        ):
            raise ValueError(
                "CSV must contain customer_name, email and issue columns."
            )

        rows = list(reader)

        if not rows:
            raise ValueError("CSV contains no customer records.")

        if len(rows) > MAX_DRAFTS_PER_SESSION:
            raise ValueError("Maximum 10 records allowed per upload.")

        for row in rows:
            draft = generate_draft(row)
            drafts[draft["id"]] = draft

            log_audit(
                "DRAFT_CREATED",
                f"Draft created for {draft['customer_name']}"
            )

        log_audit("CSV_UPLOADED", f"{len(rows)} records processed")
        flash(f"{len(rows)} drafts created successfully.")

    except (ValueError, UnicodeDecodeError, csv.Error) as error:
        flash(str(error))

    return redirect(url_for("index"))


@app.route("/approve/<draft_id>", methods=["POST"])
def approve_draft(draft_id):
    draft = drafts.get(draft_id)

    if not draft or draft["status"] != "PENDING":
        flash("Draft cannot be approved.")
        return redirect(url_for("index"))

    with get_db() as conn:
        conn.execute("""
            INSERT INTO crm_entries
            (customer_name, email, summary, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            draft["customer_name"],
            draft["email"],
            draft["issue"],
            datetime.now(timezone.utc).isoformat()
        ))

    draft["status"] = "APPROVED"

    log_audit(
        "DRAFT_APPROVED",
        f"CRM entry created for {draft['customer_name']}"
    )

    flash("Draft approved and CRM entry created.")
    return redirect(url_for("index"))


@app.route("/reject/<draft_id>", methods=["POST"])
def reject_draft(draft_id):
    draft = drafts.get(draft_id)

    if not draft or draft["status"] != "PENDING":
        flash("Draft cannot be rejected.")
        return redirect(url_for("index"))

    draft["status"] = "REJECTED"

    log_audit(
        "DRAFT_REJECTED",
        f"Draft rejected for {draft['customer_name']}"
    )

    flash("Draft rejected successfully.")
    return redirect(url_for("index"))


@app.route("/crm")
def crm():
    with get_db() as conn:
        entries = conn.execute(
            "SELECT * FROM crm_entries ORDER BY id DESC"
        ).fetchall()

    return render_template("crm.html", entries=entries)


@app.route("/audit")
def audit():
    return render_template("audit.html", logs=audit_logs)


@app.route("/reset", methods=["POST"])
def reset_demo():
    global session_cost

    drafts.clear()
    crm_entries.clear()
    audit_logs.clear()
    session_cost = 0

    with get_db() as conn:
        conn.execute("DELETE FROM crm_entries")

    log_audit("DEMO_RESET", "Demo data reset")
    flash("Demo reset completed.")

    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    init_db()
    app.run(debug=True)