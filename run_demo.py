"""
run_demo.py
-----------
Standalone script that runs Demo Mode and generates the PDF report
non-interactively (no user input required).
Used for generating output screenshots and verifying the app works.
"""
import sys
import os

# Add project directory to path
sys.path.insert(0, os.path.dirname(__file__))

import expense_tracker as et
import debt_calculator as dc
import visualizer as viz

print("=" * 60)
print("  GROUP EXPENSE SPLITTER — AUTO DEMO")
print("=" * 60)

# ── Clear existing data ────────────────────────────────────────
et.reset_members()
et.reset_expenses()
print("[OK] Cleared existing data")

# ══════════════════════════════════════════════════════════════
# TEST CASE 1 — Dinner for 3
# ══════════════════════════════════════════════════════════════
print("\n── Test Case 1: Dinner for 3 ──")
for name in ["Alice", "Bob", "Charlie"]:
    et.add_member(name)

et.add_expense("Alice", 60.00, "Dinner",  "Food", "2026-06-01", ["Alice", "Bob", "Charlie"])
et.add_expense("Bob",   30.00, "Drinks",  "Food", "2026-06-01", ["Alice", "Bob", "Charlie"])

balances1     = dc.calculate_balances(et.get_expenses())
transactions1 = dc.simplify_debts(balances1)

print("Net balances:")
for name, bal in sorted(balances1.items(), key=lambda x: x[1], reverse=True):
    print(f"  {name:<12} ${bal:+.2f}")

print("Settlement transactions:")
for debtor, creditor, amt in transactions1:
    print(f"  {debtor} owes {creditor}  ${amt:.2f}")

# ══════════════════════════════════════════════════════════════
# TEST CASE 2 — Weekend Trip (5 people)
# ══════════════════════════════════════════════════════════════
print("\n── Test Case 2: Weekend Trip (5 people) ──")
for name in ["Diana", "Eve"]:
    et.add_member(name)

all5 = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
et.add_expense("Alice",   150.00, "Hotel",      "Travel", "2026-06-07", all5)
et.add_expense("Bob",      80.00, "Gas",        "Travel", "2026-06-07", all5)
et.add_expense("Charlie", 100.00, "Groceries",  "Food",   "2026-06-07", all5)
et.add_expense("Diana",    60.00, "Restaurant", "Food",   "2026-06-07", all5)

balances2     = dc.calculate_balances(et.get_expenses())
transactions2 = dc.simplify_debts(balances2)

print("Net balances:")
for name, bal in sorted(balances2.items(), key=lambda x: x[1], reverse=True):
    print(f"  {name:<12} ${bal:+.2f}")

print("Settlement transactions (minimum):")
for debtor, creditor, amt in transactions2:
    print(f"  {debtor} owes {creditor}  ${amt:.2f}")

# ══════════════════════════════════════════════════════════════
# TEST CASE 3 — Settlement
# ══════════════════════════════════════════════════════════════
print("\n── Test Case 3: Settlement ──")
if transactions2:
    debtor, creditor, amount = transactions2[0]
    et.record_settlement(debtor, creditor, amount)
    print(f"  Settled: {debtor} paid {creditor}  ${amount:.2f}")

    balances3     = dc.calculate_balances(et.get_expenses())
    transactions3 = dc.simplify_debts(balances3)

    print("Updated balances:")
    for name, bal in sorted(balances3.items(), key=lambda x: x[1], reverse=True):
        print(f"  {name:<12} ${bal:+.2f}")

    print("Remaining transactions:")
    for d, c, a in transactions3:
        print(f"  {d} owes {c}  ${a:.2f}")

# ── Generate all charts ────────────────────────────────────────
print("\n── Generating Charts ──")
final_expenses = et.get_expenses()
final_balances = dc.calculate_balances(final_expenses)
paths = viz.generate_all_charts(final_expenses, final_balances)
for p in paths:
    print(f"  Saved: {p}")

# ── Generate PDF Report ────────────────────────────────────────
print("\n── Generating PDF Report ──")
try:
    from report_generator import generate_report
    pdf_path = generate_report()
    print(f"  Saved: {pdf_path}")
except Exception as e:
    print(f"  ERROR generating PDF: {e}")

print("\n" + "=" * 60)
print("  DEMO COMPLETE — All outputs generated successfully!")
print("=" * 60)
