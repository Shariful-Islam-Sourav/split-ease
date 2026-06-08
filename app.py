"""
app.py
------
Flask web server for the Group Expense Splitter web UI.

Run with:
    python app.py

Opens http://localhost:5000 in your browser automatically.
"""

import os
import io
import base64
import threading
import webbrowser
from flask import Flask, jsonify, request, send_from_directory

import expense_tracker as et
import debt_calculator as dc
import visualizer       as viz

# ── Flask setup ───────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static", static_url_path="")


# ─────────────────────────────────────────────────────────────────────────────
# STATIC FILE SERVING
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main SPA shell."""
    return send_from_directory("static", "index.html")


# ─────────────────────────────────────────────────────────────────────────────
# MEMBERS API
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/members", methods=["GET"])
def api_get_members():
    """Return the current members list."""
    return jsonify(et.get_members())


@app.route("/api/members", methods=["POST"])
def api_add_member():
    """Add a new member. Body: { "name": "Alice" }"""
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400
    if et.add_member(name):
        return jsonify({"success": True, "members": et.get_members()})
    return jsonify({"error": f"{name.title()} is already a member"}), 409


@app.route("/api/members/<name>", methods=["DELETE"])
def api_remove_member(name: str):
    """Remove a member by name."""
    if et.remove_member(name):
        return jsonify({"success": True, "members": et.get_members()})
    return jsonify({"error": f"{name} not found"}), 404


# ─────────────────────────────────────────────────────────────────────────────
# EXPENSES API
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/expenses", methods=["GET"])
def api_get_expenses():
    """Return all expense records."""
    return jsonify(et.get_expenses())


@app.route("/api/expenses", methods=["POST"])
def api_add_expense():
    """
    Add a new expense.
    Body: { payer, amount, description, category, date, split_among[] }
    """
    data = request.get_json() or {}

    # Validate required fields
    required = ["payer", "amount", "description", "category", "date", "split_among"]
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    # Validate amount
    try:
        amount = float(data["amount"])
        if amount <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Amount must be a positive number"}), 400

    # Read and validate split_among
    split = data.get("split_among", [])
    if not isinstance(split, list) or len(split) == 0:
        return jsonify({"error": "split_among must be a non-empty list"}), 400

    payer = data["payer"].strip().title()

    # Server-side guard: payer must always be in their own split
    # (expense_tracker.add_expense also enforces this, but belt-and-braces)
    if payer not in [n.strip().title() for n in split]:
        split = [payer] + split

    expense = et.add_expense(
        payer, amount, data["description"],
        data["category"], data["date"], split,
    )
    return jsonify({"success": True, "expense": expense}), 201


# ─────────────────────────────────────────────────────────────────────────────
# BALANCES API
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/balances", methods=["GET"])
def api_get_balances():
    """
    Return net balances and the minimum settlement transactions.

    Response:
    {
      "balances":     [{ "name": str, "amount": float }, ...],
      "transactions": [{ "from": str, "to": str, "amount": float }, ...]
    }
    """
    expenses     = et.get_expenses()
    balances     = dc.calculate_balances(expenses)
    transactions = dc.simplify_debts(balances)

    return jsonify({
        "balances": [
            {"name": k, "amount": v}
            for k, v in sorted(balances.items(), key=lambda x: x[1], reverse=True)
        ],
        "transactions": [
            {"from": d, "to": c, "amount": a}
            for d, c, a in transactions
        ],
    })


# ─────────────────────────────────────────────────────────────────────────────
# SETTLEMENT API
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/settle", methods=["POST"])
def api_settle():
    """
    Record a settlement transaction.
    Body: { "from_person": str, "to_person": str, "amount": float }
    """
    data        = request.get_json() or {}
    from_person = data.get("from_person", "").strip()
    to_person   = data.get("to_person", "").strip()
    amount      = data.get("amount")

    if not from_person or not to_person or amount is None:
        return jsonify({"error": "from_person, to_person, and amount are required"}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Amount must be a positive number"}), 400

    et.record_settlement(from_person, to_person, amount)
    return jsonify({"success": True})


# ─────────────────────────────────────────────────────────────────────────────
# STATS API (dashboard)
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/stats", methods=["GET"])
def api_stats():
    """
    Return aggregate statistics for the dashboard.

    Response:
    {
      "members_count", "expenses_count",
      "total_spent", "outstanding_debts", "outstanding_amount"
    }
    """
    expenses     = et.get_expenses()
    members      = et.get_members()
    balances     = dc.calculate_balances(expenses)
    transactions = dc.simplify_debts(balances)

    # Exclude settlement entries for "real" expense count and total
    real_expenses = [e for e in expenses if e.get("category", "").lower() != "settlement"]
    total_spent   = sum(e["amount"] for e in real_expenses)
    outstanding   = sum(t[2] for t in transactions)

    return jsonify({
        "members_count":      len(members),
        "expenses_count":     len(real_expenses),
        "total_spent":        round(total_spent, 2),
        "outstanding_debts":  len(transactions),
        "outstanding_amount": round(outstanding, 2),
    })


# ─────────────────────────────────────────────────────────────────────────────
# DEBT EVENTS API  (individual per-expense owing relationships)
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/debt-events", methods=["GET"])
def api_debt_events():
    """
    Return every individual owing relationship derived from expenses.

    For each non-settlement expense, one record is emitted per non-payer
    in split_among:
        { debtor, creditor, amount (per-person share), description,
          category, date, expense_id }

    This gives a granular view — e.g. two separate rows for
    "Bob owes Alice $20" and "Charlie owes Alice $20" from the same dinner.
    """
    expenses = et.get_expenses()
    events   = []
    for exp in expenses:
        if exp.get("category", "").lower() == "settlement":
            continue
        payer       = exp["payer"]
        amount      = exp["amount"]
        split_among = exp["split_among"]
        if not split_among:
            continue
        per_person = round(amount / len(split_among), 2)
        for person in split_among:
            if person != payer:
                events.append({
                    "debtor":      person,
                    "creditor":    payer,
                    "amount":      per_person,
                    "description": exp["description"],
                    "category":    exp["category"],
                    "date":        exp["date"],
                    "expense_id":  exp["id"],
                })
    return jsonify(events)


# ─────────────────────────────────────────────────────────────────────────────
# SETTLEMENT HISTORY API
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/api/settlement-history", methods=["GET"])
def api_settlement_history():
    """
    Return all past settlement records in reverse-chronological order.

    Each settlement is stored as a regular expense with category='Settlement'.
    The payer field  = the debtor who sent money.
    split_among[1]   = the creditor who received the money.

    Response fields: id, from, to, amount, description, date, created_at
    """
    expenses = et.get_expenses()
    history  = []
    for exp in expenses:
        if exp.get("category", "").lower() != "settlement":
            continue
        split     = exp.get("split_among", [])
        # split_among now contains only [to_person] — the creditor who received payment
        to_person = split[0] if split else ""
        history.append({
            "id":          exp["id"],
            "from":        exp["payer"],
            "to":          to_person,
            "amount":      exp["amount"],
            "description": exp["description"],
            "date":        exp["date"],
            "created_at":  exp.get("created_at", ""),
        })
    return jsonify(list(reversed(history)))   # newest first


# ─────────────────────────────────────────────────────────────────────────────
# CHARTS API
# ─────────────────────────────────────────────────────────────────────────────

def _chart_response(chart_func, *args):
    """
    Helper: call chart_func(…, buf) → encode to base64 → return JSON response.
    """
    buf = io.BytesIO()
    chart_func(*args, buf)
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")
    return jsonify({"image": f"data:image/png;base64,{img_b64}"})


@app.route("/api/charts/paid", methods=["GET"])
def chart_paid():
    """Bar chart: total amount paid per person."""
    return _chart_response(viz.bar_paid_per_person, et.get_expenses())


@app.route("/api/charts/category", methods=["GET"])
def chart_category():
    """Pie chart: spending by category."""
    return _chart_response(viz.pie_category_breakdown, et.get_expenses())


@app.route("/api/charts/balances", methods=["GET"])
def chart_balances():
    """Diverging bar chart: net balance per person."""
    expenses = et.get_expenses()
    balances = dc.calculate_balances(expenses)
    return _chart_response(viz.bar_net_balances, balances)


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Auto-open the browser after the server starts
    def _open_browser():
        import time
        time.sleep(1.2)
        webbrowser.open("http://localhost:5000")

    threading.Thread(target=_open_browser, daemon=True).start()

    print("\n" + "=" * 50)
    print("  💰  Group Expense Splitter — Web UI")
    print("  →  http://localhost:5000")
    print("  Press Ctrl+C to stop")
    print("=" * 50 + "\n")

    # debug=False is important — matplotlib and Flask debug reloader conflict
    app.run(host="0.0.0.0", port=5000, debug=False)
