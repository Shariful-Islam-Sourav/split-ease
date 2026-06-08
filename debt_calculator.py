"""
debt_calculator.py
------------------
Implements the greedy debt-simplification algorithm.

Given a list of expenses, this module:
  1. Calculates each person's net balance (total paid − total owed).
  2. Reduces that to the minimum number of transactions needed to
     settle all debts (the "who owes whom" summary).

Algorithm (greedy matching)
---------------------------
  • Creditors : people with a positive net balance (are owed money).
  • Debtors   : people with a negative net balance (owe money).
  • At each step, match the largest debtor with the largest creditor.
    The transaction amount is min(|debtor|, creditor).
  • Repeat until all balances are zero.
"""

from collections import defaultdict


# ─── Balance Calculation ──────────────────────────────────────────────────────

def calculate_balances(expenses: list[dict]) -> dict[str, float]:
    """
    Compute the net balance for every person across all expenses.

    Net balance = (total amount paid by person)
                − (total amount owed by person across all splits)

    A positive balance means the person is *owed* money.
    A negative balance means the person *owes* money.

    Parameters
    ----------
    expenses : list of expense dicts as stored in expenses.json.

    Returns
    -------
    dict mapping name → net balance (float, rounded to 2 dp).
    """
    paid  = defaultdict(float)   # how much each person actually paid
    share = defaultdict(float)   # how much each person owes in total

    for exp in expenses:
        payer        = exp["payer"]
        amount       = exp["amount"]
        split_among  = exp["split_among"]

        if not split_among:
            continue

        # Each person in split_among owes an equal share
        per_person = amount / len(split_among)

        # Accumulate totals
        paid[payer] += amount
        for person in split_among:
            share[person] += per_person

    # Collect every name that appears in either dict
    all_names = set(paid.keys()) | set(share.keys())

    balances = {}
    for name in all_names:
        net = paid.get(name, 0.0) - share.get(name, 0.0)
        balances[name] = round(net, 2)

    return balances


# ─── Debt Simplification (Greedy) ────────────────────────────────────────────

def simplify_debts(balances: dict[str, float]) -> list[tuple[str, str, float]]:
    """
    Produce the minimum set of transactions to settle all debts.

    Uses a greedy algorithm:
      1. Separate people into creditors (+) and debtors (−).
      2. Sort both lists by absolute value (largest first).
      3. Match the biggest debtor with the biggest creditor.
         The transaction amount = min(|debtor balance|, creditor balance).
      4. Reduce both balances by that amount.
      5. If a balance reaches zero, remove from the list.
      6. Repeat until both lists are empty.

    Parameters
    ----------
    balances : dict from calculate_balances().

    Returns
    -------
    List of (debtor, creditor, amount) tuples — i.e.
    "debtor owes creditor *amount*".
    """
    # Build mutable lists of (name, balance) ignoring near-zero balances
    EPSILON = 1e-9   # floating-point tolerance

    creditors = []   # people owed money  (positive balance)
    debtors   = []   # people owing money (negative balance)

    for name, bal in balances.items():
        if bal > EPSILON:
            creditors.append([name, bal])
        elif bal < -EPSILON:
            debtors.append([name, -bal])   # store as positive magnitude

    # Sort descending by amount for greedy matching
    creditors.sort(key=lambda x: x[1], reverse=True)
    debtors.sort(key=lambda x: x[1], reverse=True)

    transactions = []

    # Greedy loop
    while creditors and debtors:
        creditor_name, credit_amount = creditors[0]
        debtor_name,   debt_amount   = debtors[0]

        # The settlement is the smaller of the two amounts
        settle_amount = round(min(credit_amount, debt_amount), 2)

        if settle_amount < EPSILON:
            break   # nothing left to settle

        transactions.append((debtor_name, creditor_name, settle_amount))

        # Reduce balances
        creditors[0][1] -= settle_amount
        debtors[0][1]   -= settle_amount

        # Drop exhausted entries
        if creditors[0][1] < EPSILON:
            creditors.pop(0)
        if debtors[0][1] < EPSILON:
            debtors.pop(0)

        # Re-sort to keep greedy property (after partial settlement the
        # order may change)
        creditors.sort(key=lambda x: x[1], reverse=True)
        debtors.sort(key=lambda x: x[1], reverse=True)

    return transactions


# ─── Convenience helpers ──────────────────────────────────────────────────────

def get_debts_for_person(
    person: str,
    transactions: list[tuple[str, str, float]],
) -> dict:
    """
    Filter the full transaction list to those involving *person*.

    Returns a dict with two keys:
      'owes'    : list of (creditor, amount) where person is the debtor
      'is_owed' : list of (debtor, amount)  where person is the creditor
    """
    owes    = [(c, a) for d, c, a in transactions if d == person]
    is_owed = [(d, a) for d, c, a in transactions if c == person]
    return {"owes": owes, "is_owed": is_owed}
