"""
main.py
-------
Entry point for the Group Expense Splitter CLI application.

Run with:
    python main.py

The menu-driven interface loops until the user selects 'Exit'.
For a better experience, use the web UI:
    python app.py
"""

import sys
import os
from datetime import datetime

# ── Third-party imports (install via: pip install -r requirements.txt) ────────
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

# ── Local modules ─────────────────────────────────────────────────────────────
import expense_tracker as et
import debt_calculator as dc
import visualizer       as viz

# ── Rich console (handles colors, formatting) ─────────────────────────────────
console = Console()


# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def print_banner():
    """Print the application header banner."""
    banner   = Text("💰  Group Expense Splitter", style="bold cyan", justify="center")
    subtitle = Text("Splitwise-style CLI · Track · Split · Settle",
                    justify="center", style="dim white")
    console.print()
    console.print(Panel(
        f"{banner}\n{subtitle}",
        border_style="cyan",
        padding=(1, 4),
    ))
    console.print()


def print_menu():
    """Print the numbered main menu."""
    console.print(Panel(
        "[bold cyan]MAIN MENU[/bold cyan]\n\n"
        "  [bold white]1.[/bold white]  Add Member\n"
        "  [bold white]2.[/bold white]  View Members\n"
        "  [bold white]3.[/bold white]  Remove Member\n"
        "  [bold white]4.[/bold white]  Add Expense\n"
        "  [bold white]5.[/bold white]  View All Expenses\n"
        "  [bold white]6.[/bold white]  View Balances & Who Owes Whom\n"
        "  [bold white]7.[/bold white]  Settle a Debt\n"
        "  [bold white]8.[/bold white]  Generate Charts (save to output/)\n"
        "  [bold white]9.[/bold white]  Generate PDF Report\n"
        "  [bold white]0.[/bold white]  [red]Exit[/red]",
        border_style="cyan",
        padding=(0, 2),
    ))


def prompt(text: str) -> str:
    """Prompt the user for input and return the stripped string."""
    return console.input(f"  [bold cyan]▶[/bold cyan]  {text}: ").strip()


def success(msg: str):
    console.print(f"  [bold green]✔[/bold green]  {msg}")


def error(msg: str):
    console.print(f"  [bold red]✘[/bold red]  {msg}")


def info(msg: str):
    console.print(f"  [bold cyan]ℹ[/bold cyan]  {msg}")


# ─────────────────────────────────────────────────────────────────────────────
# MENU ACTIONS
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Add Member ─────────────────────────────────────────────────────────────
def action_add_member():
    console.print()
    name = prompt("Enter member name")
    if not name:
        error("Name cannot be empty.")
        return
    if et.add_member(name):
        success(f"Member [bold]{name.title()}[/bold] added.")
    else:
        error(f"[bold]{name.title()}[/bold] is already in the group.")


# ── 2. View Members ───────────────────────────────────────────────────────────
def action_view_members():
    members = et.get_members()
    console.print()
    if not members:
        info("No members yet. Add some with option 1.")
        return

    table = Table(title="Group Members", box=box.ROUNDED,
                  border_style="cyan", header_style="bold cyan")
    table.add_column("#",    style="dim",        width=4)
    table.add_column("Name", style="bold white", min_width=20)

    for i, name in enumerate(members, 1):
        table.add_row(str(i), name)

    console.print(table)


# ── 3. Remove Member ──────────────────────────────────────────────────────────
def action_remove_member():
    members = et.get_members()
    console.print()
    if not members:
        info("No members to remove.")
        return

    info("Current members: " + ", ".join(members))
    name = prompt("Enter the name of the member to remove").title()

    if name not in members:
        error(f"[bold]{name}[/bold] is not a member.")
        return

    confirm = prompt(f"Remove [bold]{name}[/bold]? (yes/no)")
    if confirm.lower() != "yes":
        info("Cancelled.")
        return

    if et.remove_member(name):
        success(f"Member [bold]{name}[/bold] removed. Their expense history is preserved.")
    else:
        error("Could not remove member.")


# ── 4. Add Expense ────────────────────────────────────────────────────────────
def action_add_expense():
    console.print()
    members = et.get_members()
    if not members:
        error("No members found. Add members first (option 1).")
        return
    if len(members) < 2:
        error("You need at least 2 members to split an expense.")
        return

    # Show available members for reference
    info("Current members: " + ", ".join(members))

    payer = prompt("Who paid? (name)").title()
    if payer not in members:
        error(f"{payer} is not a member. Add them first.")
        return

    try:
        amount = float(prompt("Amount (e.g. 45.00)"))
    except ValueError:
        error("Invalid amount. Please enter a number.")
        return

    description = prompt("Description (e.g. Dinner at Nobu)")
    category    = prompt("Category (e.g. Food, Travel, Utilities)")
    date_str    = prompt("Date (YYYY-MM-DD, or press Enter for today)")
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    info("Split among which members? (comma-separated, or 'all')")
    split_input = prompt("Names").strip()
    if split_input.lower() == "all":
        split_among = members
    else:
        split_among = [n.strip().title() for n in split_input.split(",")]
        invalid = [n for n in split_among if n not in members]
        if invalid:
            error(f"Unknown members: {', '.join(invalid)}")
            return

    expense = et.add_expense(payer, amount, description, category,
                             date_str, split_among)
    per_head = amount / len(split_among)
    success(
        f"Expense #{expense['id']} added: [bold]{description}[/bold] "
        f"${amount:.2f} (${per_head:.2f}/person)"
    )


# ── 5. View All Expenses ──────────────────────────────────────────────────────
def action_view_expenses():
    expenses = et.get_expenses()
    console.print()
    if not expenses:
        info("No expenses recorded yet.")
        return

    table = Table(title="Expense Log", box=box.ROUNDED,
                  border_style="cyan", header_style="bold cyan")
    table.add_column("ID",          style="dim",        width=4)
    table.add_column("Date",        style="white",      width=12)
    table.add_column("Payer",       style="bold white", width=12)
    table.add_column("Description", style="white",      min_width=20)
    table.add_column("Category",    style="yellow",     width=12)
    table.add_column("Amount",      style="bold green", width=10, justify="right")
    table.add_column("Split Among", style="dim white",  min_width=20)

    for exp in expenses:
        settled_tag = " [dim](settled)[/dim]" if exp.get("settled") else ""
        table.add_row(
            str(exp["id"]),
            exp["date"],
            exp["payer"],
            exp["description"] + settled_tag,
            exp["category"],
            f"${exp['amount']:.2f}",
            ", ".join(exp["split_among"]),
        )

    console.print(table)


# ── 6. View Balances & Debts ──────────────────────────────────────────────────
def action_view_balances():
    expenses = et.get_expenses()
    console.print()
    if not expenses:
        info("No expenses to calculate balances from.")
        return

    balances     = dc.calculate_balances(expenses)
    transactions = dc.simplify_debts(balances)

    # ── Net balance table ──────────────────────────────────────────────────
    bal_table = Table(title="Net Balances", box=box.ROUNDED,
                      border_style="cyan", header_style="bold cyan")
    bal_table.add_column("Person",      style="bold white", min_width=15)
    bal_table.add_column("Net Balance", style="bold",       width=14, justify="right")
    bal_table.add_column("Status",      width=22)

    for name, bal in sorted(balances.items(), key=lambda x: x[1], reverse=True):
        if bal > 0:
            color  = "green"
            status = "✔ Is owed money"
        elif bal < 0:
            color  = "red"
            status = "✘ Owes money"
        else:
            color  = "dim"
            status = "— Settled"
        bal_table.add_row(name, f"[{color}]${bal:+.2f}[/{color}]", status)

    console.print(bal_table)
    console.print()

    # ── Who Owes Whom ──────────────────────────────────────────────────────
    if not transactions:
        success("All debts are settled! 🎉")
        return

    debt_table = Table(title="Settlement Transactions (Minimum)", box=box.ROUNDED,
                       border_style="yellow", header_style="bold yellow")
    debt_table.add_column("Debtor",   style="bold red",   min_width=12)
    debt_table.add_column("",         width=6)
    debt_table.add_column("Creditor", style="bold green", min_width=12)
    debt_table.add_column("Amount",   style="bold white", width=12, justify="right")

    for debtor, creditor, amount in transactions:
        debt_table.add_row(debtor, "owes →", creditor, f"${amount:.2f}")

    console.print(debt_table)


# ── 7. Settle a Debt ──────────────────────────────────────────────────────────
def action_settle_debt():
    console.print()
    expenses     = et.get_expenses()
    balances     = dc.calculate_balances(expenses)
    transactions = dc.simplify_debts(balances)

    if not transactions:
        success("No outstanding debts to settle! 🎉")
        return

    # Display current debts
    console.print("[bold yellow]Outstanding debts:[/bold yellow]")
    for i, (debtor, creditor, amount) in enumerate(transactions, 1):
        console.print(
            f"  [bold]{i}.[/bold]  {debtor} owes {creditor}  "
            f"[bold green]${amount:.2f}[/bold green]"
        )

    console.print()
    try:
        choice = int(prompt("Enter the number of the debt to settle (0 to cancel)"))
    except ValueError:
        error("Invalid input.")
        return

    if choice == 0:
        info("Cancelled.")
        return
    if choice < 1 or choice > len(transactions):
        error("Invalid selection.")
        return

    debtor, creditor, amount = transactions[choice - 1]
    et.record_settlement(debtor, creditor, amount)
    success(
        f"Settlement recorded: [bold]{debtor}[/bold] paid "
        f"[bold]{creditor}[/bold]  [bold green]${amount:.2f}[/bold green]"
    )


# ── 8. Generate Charts ────────────────────────────────────────────────────────
def action_generate_charts():
    console.print()
    expenses = et.get_expenses()
    if not expenses:
        error("No expenses found. Add expenses first.")
        return

    balances = dc.calculate_balances(expenses)

    info("Generating charts…")
    paths = viz.generate_all_charts(expenses, balances)
    for p in paths:
        success(f"Saved → [bold]{p}[/bold]")


# ── 9. Generate PDF Report ────────────────────────────────────────────────────
def action_generate_pdf():
    """Generate the short_report.pdf using reportlab."""
    console.print()
    info("Generating short_report.pdf…")
    try:
        from report_generator import generate_report
        path = generate_report()
        success(f"Report saved → [bold]{path}[/bold]")
    except ImportError:
        error("reportlab is required. Run: pip install reportlab")
    except Exception as exc:
        error(f"Failed to generate report: {exc}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print_banner()
    info("Tip: Run [bold]python app.py[/bold] for the web interface.")
    console.print()

    # Dispatch table: menu option → action function
    actions = {
        "1": action_add_member,
        "2": action_view_members,
        "3": action_remove_member,
        "4": action_add_expense,
        "5": action_view_expenses,
        "6": action_view_balances,
        "7": action_settle_debt,
        "8": action_generate_charts,
        "9": action_generate_pdf,
    }

    while True:
        print_menu()
        choice = prompt("Select an option").strip()

        if choice == "0":
            console.print()
            console.print(Panel(
                "[bold cyan]Goodbye! 👋[/bold cyan]  "
                "Thanks for using Group Expense Splitter.",
                border_style="cyan", padding=(0, 2),
            ))
            console.print()
            sys.exit(0)

        action = actions.get(choice)
        if action:
            action()
        else:
            error("Invalid option. Please enter a number between 0 and 9.")

        console.print()   # spacing between actions


if __name__ == "__main__":
    main()
