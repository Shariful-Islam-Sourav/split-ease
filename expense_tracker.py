"""
expense_tracker.py
------------------
Core logic for the Group Expense Splitter application.
Handles member management, expense logging, and data persistence
using JSON files stored in the data/ directory.
"""

import json
import os
from datetime import datetime


# ─── File paths for persistent storage ───────────────────────────────────────
DATA_DIR      = os.path.join(os.path.dirname(__file__), "data")
MEMBERS_FILE  = os.path.join(DATA_DIR, "members.json")
EXPENSES_FILE = os.path.join(DATA_DIR, "expenses.json")


def _ensure_data_dir():
    """Create the data/ directory if it doesn't already exist."""
    os.makedirs(DATA_DIR, exist_ok=True)


# ─── Low-level JSON helpers ───────────────────────────────────────────────────

def _load_json(filepath: str, default):
    """Load JSON from a file, returning *default* if the file is missing."""
    _ensure_data_dir()
    if not os.path.exists(filepath):
        return default
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(filepath: str, data) -> None:
    """Persist *data* to *filepath* as formatted JSON."""
    _ensure_data_dir()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ─── Member Management ────────────────────────────────────────────────────────

def get_members() -> list:
    """Return the list of all group members (names as strings)."""
    return _load_json(MEMBERS_FILE, [])


def add_member(name: str) -> bool:
    """
    Add a new member to the group.

    Returns True if added successfully, False if the member already exists.
    Names are stored in title-case to avoid duplicates like 'alice'/'Alice'.
    """
    name = name.strip().title()
    members = get_members()
    if name in members:
        return False          # duplicate — do not add
    members.append(name)
    _save_json(MEMBERS_FILE, members)
    return True


def remove_member(name: str) -> bool:
    """
    Remove a member from the group.

    Existing expenses involving this member are preserved for historical
    accuracy — only the members list is updated.

    Returns True if removed successfully, False if not found.
    """
    name = name.strip().title()
    members = get_members()
    if name not in members:
        return False
    members.remove(name)
    _save_json(MEMBERS_FILE, members)
    return True


def reset_members() -> None:
    """Clear all members (used for testing / fresh start)."""
    _save_json(MEMBERS_FILE, [])


# ─── Expense Management ───────────────────────────────────────────────────────

def get_expenses() -> list:
    """Return the full list of expense records."""
    return _load_json(EXPENSES_FILE, [])


def add_expense(
    payer: str,
    amount: float,
    description: str,
    category: str,
    date: str,
    split_among: list,
) -> dict:
    """
    Record a new expense and persist it to expenses.json.

    Parameters
    ----------
    payer        : Name of the person who paid.
    amount       : Total amount paid (positive float).
    description  : Short description, e.g. "Dinner at Nobu".
    category     : Category label, e.g. "Food", "Travel".
    date         : Date string in YYYY-MM-DD format.
    split_among  : List of names (including the payer) who share the cost.

    Returns the newly created expense record as a dict.
    """
    expenses = get_expenses()

    # Normalise all names consistently
    payer       = payer.strip().title()
    split_among = [n.strip().title() for n in split_among]

    # Always include the payer in the split.
    # If Alice pays $60 for herself + Bob + Charlie, her $20 share must be
    # deducted so that Bob and Charlie each owe her $20 (not $30).
    if payer not in split_among:
        split_among = [payer] + split_among

    # Build the expense record
    expense = {
        "id":           len(expenses) + 1,          # simple sequential ID
        "payer":        payer,
        "amount":       round(float(amount), 2),
        "description":  description.strip(),
        "category":     category.strip().title(),
        "date":         date,
        "split_among":  split_among,
        "settled":      False,
        "created_at":   datetime.now().isoformat(),
    }

    expenses.append(expense)
    _save_json(EXPENSES_FILE, expenses)
    return expense


def reset_expenses() -> None:
    """Clear all expenses (used for testing / fresh start)."""
    _save_json(EXPENSES_FILE, [])


# ─── Settlement ───────────────────────────────────────────────────────────────

def record_settlement(from_person: str, to_person: str, amount: float) -> None:
    """
    Persist a settlement transaction to expenses.json.

    Accounting model
    ----------------
    A settlement is stored as an expense where:
      - payer      = from_person  (the debtor who physically hands over money)
      - split_among = [to_person] (only the creditor "consumes" the full payment)

    Why split_among=[to_person] and NOT [from_person, to_person]?
    ─────────────────────────────────────────────────────────────
    calculate_balances computes:  net = total_paid − total_share

    If Bob settles $1 000 owed to Alice:
      split_among = [to_person] = [Alice]        ← CORRECT
        Bob:   paid += 1000,  share += 0    →  net Δ = +1000  (full debt cleared)
        Alice: paid += 0,     share += 1000 →  net Δ = −1000  (full credit removed)

      split_among = [Bob, Alice]                  ← old bug (cleared only half)
        Bob:   paid += 1000,  share += 500  →  net Δ = +500   ✗ half remaining
        Alice: paid += 0,     share += 500  →  net Δ = −500   ✗ half remaining
    """
    from_person = from_person.strip().title()
    to_person   = to_person.strip().title()
    expenses    = get_expenses()

    settlement = {
        "id":          len(expenses) + 1,
        "payer":       from_person,           # debtor — paid the money
        "amount":      round(float(amount), 2),
        "description": f"Settlement: {from_person} → {to_person}",
        "category":    "Settlement",
        "date":        datetime.now().strftime("%Y-%m-%d"),
        "split_among": [to_person],           # ← only creditor; full amount offsets
        "settled":     True,
        "created_at":  datetime.now().isoformat(),
    }
    expenses.append(settlement)
    _save_json(EXPENSES_FILE, expenses)
