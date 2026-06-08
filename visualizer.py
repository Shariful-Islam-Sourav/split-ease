"""
visualizer.py
-------------
Generates matplotlib charts for the Group Expense Splitter.

Each chart function accepts an optional `output` parameter:
  - If output is None  → saves PNG to the output/ directory (file mode).
  - If output is a file-like object (e.g. BytesIO) → writes PNG to it (buffer mode).

Charts produced
---------------
1. paid_per_person   — Bar chart: total amount paid by each member.
2. category_breakdown — Pie chart: expense breakdown by category.
3. net_balances       — Diverging bar chart: net balance per person.

All charts use a teal color palette and 150 dpi resolution.
"""

import os
import matplotlib
matplotlib.use("Agg")          # non-interactive backend — safe for CLI and web
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from collections import defaultdict

# ─── Output directory ─────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

# ─── Color palette (teal family) ─────────────────────────────────────────────
TEAL_MAIN   = "#0D9488"
TEAL_LIGHT  = "#5EEAD4"
ACCENT_POS  = "#0D9488"   # positive / paid — teal
ACCENT_NEG  = "#F43F5E"   # negative / owes — rose
PIE_COLORS  = [
    "#0D9488", "#14B8A6", "#2DD4BF", "#5EEAD4",
    "#F59E0B", "#EF4444", "#6366F1", "#EC4899",
]


def _apply_style():
    """Apply a clean, consistent whitegrid style to the current figure."""
    try:
        plt.style.use("seaborn-v0_8-whitegrid")
    except OSError:
        plt.style.use("ggplot")


def _ensure_output_dir():
    """Create the output/ directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _save(fig, output, filename: str):
    """
    Save *fig* either to a buffer or to a file in output/.

    Parameters
    ----------
    fig      : matplotlib Figure object.
    output   : None → save to file; file-like → write to it.
    filename : Basename for the output file (used only in file mode).

    Returns the file path (file mode) or None (buffer mode).
    """
    if output is not None:
        # Buffer mode: used by the Flask web server to serve charts inline
        fig.savefig(output, dpi=150, bbox_inches="tight", format="png")
        plt.close(fig)
        return None
    else:
        # File mode: save to the output/ directory
        _ensure_output_dir()
        path = os.path.join(OUTPUT_DIR, filename)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return path


# ─── Chart 1: Total Paid Per Person ──────────────────────────────────────────

def bar_paid_per_person(expenses: list, output=None):
    """
    Create a bar chart showing how much each person paid in total.

    Parameters
    ----------
    expenses : list of expense dicts (from expense_tracker.get_expenses()).
    output   : Optional file-like object; if None, saves to output/ directory.

    Returns the file path (file mode) or None (buffer mode).
    """
    _apply_style()

    # Aggregate total paid per person, excluding settlement entries
    paid = defaultdict(float)
    for exp in expenses:
        if exp.get("category", "").lower() != "settlement":
            paid[exp["payer"]] += exp["amount"]

    if not paid:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.text(0.5, 0.5, "No expense data available",
                ha="center", va="center", fontsize=14, color="gray")
        return _save(fig, output, "paid_per_person.png")

    names   = list(paid.keys())
    amounts = [paid[n] for n in names]

    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.bar(names, amounts, color=TEAL_MAIN, edgecolor="white",
                  linewidth=1.2, width=0.55)

    # Label each bar with its dollar value
    for bar, amt in zip(bars, amounts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(amounts) * 0.015,
            f"${amt:.2f}",
            ha="center", va="bottom",
            fontsize=11, fontweight="bold", color="#1F2937",
        )

    ax.set_title("Total Amount Paid Per Person", fontsize=15,
                 fontweight="bold", pad=16, color="#111827")
    ax.set_xlabel("Person", fontsize=12, color="#374151")
    ax.set_ylabel("Amount Paid (USD)", fontsize=12, color="#374151")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0f"))
    ax.set_ylim(0, max(amounts) * 1.18)
    ax.tick_params(axis="both", labelsize=11)
    fig.tight_layout()

    return _save(fig, output, "paid_per_person.png")


# ─── Chart 2: Category Breakdown (Pie) ───────────────────────────────────────

def pie_category_breakdown(expenses: list, output=None):
    """
    Create a pie chart showing the proportion of spending by category.

    Parameters
    ----------
    expenses : list of expense dicts.
    output   : Optional file-like object; if None, saves to output/ directory.

    Returns the file path (file mode) or None (buffer mode).
    """
    _apply_style()

    # Aggregate by category, excluding settlement entries
    cat_totals = defaultdict(float)
    for exp in expenses:
        cat = exp.get("category", "Other")
        if cat.lower() != "settlement":
            cat_totals[cat] += exp["amount"]

    if not cat_totals:
        fig, ax = plt.subplots(figsize=(7, 7))
        ax.text(0.5, 0.5, "No expense data available",
                ha="center", va="center", fontsize=14, color="gray")
        return _save(fig, output, "category_breakdown.png")

    labels  = list(cat_totals.keys())
    sizes   = [cat_totals[l] for l in labels]
    colors  = PIE_COLORS[:len(labels)]

    fig, ax = plt.subplots(figsize=(8, 7))

    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        pctdistance=0.82,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 12},
    )

    # Bold percentage labels
    for autotext in autotexts:
        autotext.set_fontsize(11)
        autotext.set_fontweight("bold")

    ax.set_title("Expense Breakdown by Category", fontsize=15,
                 fontweight="bold", pad=20, color="#111827")

    # Add a legend showing dollar totals
    legend_labels = [f"{l}: ${cat_totals[l]:.2f}" for l in labels]
    ax.legend(wedges, legend_labels, loc="lower center",
              bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=10,
              framealpha=0.9)

    fig.tight_layout()
    return _save(fig, output, "category_breakdown.png")


# ─── Chart 3: Net Balances Per Person ────────────────────────────────────────

def bar_net_balances(balances: dict, output=None):
    """
    Create a diverging bar chart of net balances.

    Positive bars (teal)  → person is owed money.
    Negative bars (rose)  → person owes money.

    Parameters
    ----------
    balances : dict from debt_calculator.calculate_balances().
    output   : Optional file-like object; if None, saves to output/ directory.

    Returns the file path (file mode) or None (buffer mode).
    """
    _apply_style()

    if not balances:
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.text(0.5, 0.5, "No balance data available",
                ha="center", va="center", fontsize=14, color="gray")
        return _save(fig, output, "net_balances.png")

    # Sort by balance descending (creditors first)
    sorted_items = sorted(balances.items(), key=lambda x: x[1], reverse=True)
    names  = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]
    colors = [ACCENT_POS if v >= 0 else ACCENT_NEG for v in values]

    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.bar(names, values, color=colors, edgecolor="white",
                  linewidth=1.2, width=0.55)

    # Draw a zero baseline
    ax.axhline(0, color="#6B7280", linewidth=1.2, linestyle="--", alpha=0.7)

    # Label each bar
    for bar, val in zip(bars, values):
        offset = max(abs(v) for v in values) * 0.025
        y_pos  = val + offset if val >= 0 else val - offset
        va     = "bottom" if val >= 0 else "top"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            y_pos,
            f"${val:+.2f}",
            ha="center", va=va,
            fontsize=11, fontweight="bold", color="#1F2937",
        )

    ax.set_title("Net Balance Per Person", fontsize=15,
                 fontweight="bold", pad=16, color="#111827")
    ax.set_xlabel("Person", fontsize=12, color="#374151")
    ax.set_ylabel("Net Balance (USD)", fontsize=12, color="#374151")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.0f"))
    ax.tick_params(axis="both", labelsize=11)

    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=ACCENT_POS, label="Is owed money (+)"),
        Patch(facecolor=ACCENT_NEG, label="Owes money (−)"),
    ]
    ax.legend(handles=legend_elements, fontsize=10, loc="upper right",
              framealpha=0.9)

    fig.tight_layout()
    return _save(fig, output, "net_balances.png")


# ─── Convenience: generate all three charts to files ─────────────────────────

def generate_all_charts(expenses: list, balances: dict) -> list:
    """
    Generate all three charts, save to output/, and return their file paths.

    Parameters
    ----------
    expenses : from expense_tracker.get_expenses()
    balances : from debt_calculator.calculate_balances(expenses)
    """
    return [
        bar_paid_per_person(expenses),
        pie_category_breakdown(expenses),
        bar_net_balances(balances),
    ]
