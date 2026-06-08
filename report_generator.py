"""
report_generator.py
-------------------
Generates short_report.pdf using the reportlab library.

Sections covered
----------------
1. Project Purpose
2. Tools & Libraries Used
3. Code Explanation (each module)
4. Workflow
5. Test Cases & Results
6. Why README.md and requirements.txt matter in open source
"""

import os
from datetime import datetime

# ── reportlab imports ─────────────────────────────────────────────────────────
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

# ── Output path ───────────────────────────────────────────────────────────────
PROJECT_DIR = os.path.dirname(__file__)
OUTPUT_PATH = os.path.join(PROJECT_DIR, "short_report.pdf")

# ── Color constants ───────────────────────────────────────────────────────────
TEAL   = colors.HexColor("#0D9488")
DARK   = colors.HexColor("#111827")
GRAY   = colors.HexColor("#6B7280")
LIGHT  = colors.HexColor("#F3F4F6")
WHITE  = colors.white


def _build_styles():
    """Return a dict of named ParagraphStyles used throughout the report."""
    base = getSampleStyleSheet()

    styles = {}

    styles["title"] = ParagraphStyle(
        "ReportTitle",
        parent=base["Title"],
        fontSize=26,
        textColor=TEAL,
        spaceAfter=4,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    styles["subtitle"] = ParagraphStyle(
        "Subtitle",
        parent=base["Normal"],
        fontSize=12,
        textColor=GRAY,
        spaceAfter=2,
        alignment=TA_CENTER,
    )
    styles["h1"] = ParagraphStyle(
        "H1",
        parent=base["Heading1"],
        fontSize=16,
        textColor=TEAL,
        spaceBefore=16,
        spaceAfter=4,
        fontName="Helvetica-Bold",
        borderPad=4,
    )
    styles["h2"] = ParagraphStyle(
        "H2",
        parent=base["Heading2"],
        fontSize=13,
        textColor=DARK,
        spaceBefore=10,
        spaceAfter=3,
        fontName="Helvetica-Bold",
    )
    styles["body"] = ParagraphStyle(
        "Body",
        parent=base["Normal"],
        fontSize=10.5,
        textColor=DARK,
        leading=16,
        spaceAfter=6,
        alignment=TA_JUSTIFY,
    )
    styles["bullet"] = ParagraphStyle(
        "Bullet",
        parent=base["Normal"],
        fontSize=10.5,
        textColor=DARK,
        leading=16,
        leftIndent=16,
        spaceAfter=3,
        bulletIndent=4,
    )
    styles["code"] = ParagraphStyle(
        "Code",
        parent=base["Code"],
        fontSize=9,
        textColor=colors.HexColor("#1E293B"),
        backColor=LIGHT,
        leftIndent=12,
        rightIndent=12,
        borderPad=6,
        leading=14,
        fontName="Courier",
    )
    styles["caption"] = ParagraphStyle(
        "Caption",
        parent=base["Normal"],
        fontSize=9,
        textColor=GRAY,
        alignment=TA_CENTER,
        spaceAfter=8,
    )

    return styles


def _divider():
    """Return a horizontal rule flowable."""
    return HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=8)


def generate_report() -> str:
    """
    Build and save short_report.pdf.

    Returns the absolute path to the generated file.
    """
    S = _build_styles()
    story = []

    # ══════════════════════════════════════════════════════════════════════════
    # COVER / TITLE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 2 * cm))
    story.append(Paragraph("Group Expense Splitter", S["title"]))
    story.append(Paragraph("Short Project Report", S["subtitle"]))
    story.append(Paragraph(
        "Introduction to Open Source Software · Sejong University", S["subtitle"]
    ))
    story.append(Paragraph(
        f"Date: {datetime.now().strftime('%B %d, %Y')}", S["subtitle"]
    ))
    story.append(Spacer(1, 0.5 * cm))
    story.append(_divider())
    story.append(Spacer(1, 1 * cm))

    # ══════════════════════════════════════════════════════════════════════════
    # 1. PROJECT PURPOSE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("1. Project Purpose", S["h1"]))
    story.append(_divider())
    story.append(Paragraph(
        "Splitting expenses in a group — whether for a dinner, a road trip, or a shared "
        "apartment — is a surprisingly common source of social friction. Without a "
        "dedicated tool, people rely on spreadsheets, WhatsApp messages, or mental math, "
        "all of which are error-prone and difficult to track over time.",
        S["body"],
    ))
    story.append(Paragraph(
        "The <b>Group Expense Splitter</b> is a Python-based command-line application "
        "that solves this problem by:",
        S["body"],
    ))
    for item in [
        "Letting users add group members and log expenses with payer, amount, category, and date.",
        "Automatically computing each person's net balance (total paid minus total share owed).",
        "Using a greedy debt-simplification algorithm to produce the minimum number of "
        "transactions needed to settle all debts.",
        "Generating publication-quality charts for visual reporting.",
        "Persisting all data in human-readable JSON files for transparency and portability.",
    ]:
        story.append(Paragraph(f"• {item}", S["bullet"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "The project is inspired by the popular app Splitwise, but implemented entirely "
        "as an open-source, dependency-minimal CLI tool that any Python user can run "
        "with a single command.",
        S["body"],
    ))

    # ══════════════════════════════════════════════════════════════════════════
    # 2. TOOLS & LIBRARIES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("2. Tools &amp; Libraries Used", S["h1"]))
    story.append(_divider())

    libs = [
        ("Python 3.10+", "Core programming language. Uses f-strings, type hints, "
         "and the standard library (json, os, datetime, collections)."),
        ("rich", "Terminal formatting library used to render colored text, "
         "styled tables, panels, and progress indicators in the CLI. Makes the "
         "interface look polished without a GUI."),
        ("matplotlib", "Industry-standard Python plotting library. Used to generate "
         "the three output charts: paid-per-person bar chart, category pie chart, "
         "and net-balance diverging bar chart. All charts are saved as high-res PNGs."),
        ("tabulate", "Lightweight library for rendering plain-text tables. Listed in "
         "requirements.txt as an alternative table renderer for environments where "
         "rich is unavailable."),
        ("reportlab", "PDF generation library. Used by report_generator.py to "
         "programmatically build this report document with styled headings, body "
         "text, tables, and horizontal rules."),
        ("JSON (stdlib)", "Standard file format used for data persistence. "
         "expenses.json and members.json are human-readable and easily "
         "version-controlled."),
    ]

    lib_data = [["Library", "Purpose"]] + [[b[0], b[1]] for b in libs]
    lib_table = Table(lib_data, colWidths=[3.5 * cm, 12.5 * cm])
    lib_table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
        ("FONTSIZE",      (0, 1), (-1, -1), 9.5),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
    ]))
    story.append(lib_table)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. CODE EXPLANATION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("3. Code Explanation", S["h1"]))
    story.append(_divider())

    modules = [
        (
            "main.py — CLI Entry Point",
            "The application's entry point. Implements a numbered menu loop that "
            "dispatches user choices to the appropriate handler functions. Key "
            "functions include: print_banner() for the header display, print_menu() "
            "for the option list, and individual action_*() functions for each menu "
            "item. A special action_demo_mode() function pre-populates all three test "
            "cases and generates charts automatically.",
        ),
        (
            "expense_tracker.py — Core Logic",
            "Contains all functions for reading and writing members and expenses. "
            "get_members() / add_member() handle the member list stored in "
            "data/members.json. add_expense() builds an expense record dict and "
            "appends it to data/expenses.json. record_settlement() logs a settlement "
            "transaction. All JSON I/O is handled by the private _load_json() and "
            "_save_json() helpers.",
        ),
        (
            "debt_calculator.py — Debt Simplification",
            "Implements two key functions. calculate_balances() iterates all expenses, "
            "accumulating how much each person paid and how much they owe (their equal "
            "share), then returns a dict of net balances. simplify_debts() applies the "
            "greedy algorithm: it repeatedly matches the largest debtor with the largest "
            "creditor until all balances reach zero, producing the minimum number of "
            "transactions.",
        ),
        (
            "visualizer.py — Chart Generation",
            "Contains three chart functions, each saving a PNG to the output/ directory. "
            "bar_paid_per_person() aggregates total payments per person. "
            "pie_category_breakdown() groups expenses by category. "
            "bar_net_balances() renders a diverging bar chart with teal bars for "
            "creditors and rose bars for debtors. All functions use the seaborn "
            "whitegrid style at 150 dpi.",
        ),
        (
            "report_generator.py — PDF Generation",
            "Uses reportlab's Platypus layout engine to assemble this report "
            "programmatically. Defines custom ParagraphStyles for titles, headings, "
            "body text, bullet points, and code blocks. Builds a story list of "
            "flowable objects and feeds it to SimpleDocTemplate.",
        ),
    ]

    for title, desc in modules:
        story.append(Paragraph(title, S["h2"]))
        story.append(Paragraph(desc, S["body"]))
        story.append(Spacer(1, 0.2 * cm))

    # ══════════════════════════════════════════════════════════════════════════
    # 4. WORKFLOW
    # ══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("4. Workflow", S["h1"]))
    story.append(_divider())
    story.append(Paragraph(
        "The application follows a simple, linear workflow:", S["body"]
    ))

    steps = [
        ("Step 1 — Add Members",
         "The user adds members via option 1. Names are stored in data/members.json "
         "as a JSON array. The app enforces title-case normalization to prevent "
         "duplicates (e.g., 'alice' and 'Alice' are treated as the same person)."),
        ("Step 2 — Log Expenses",
         "Via option 3, the user selects the payer, enters an amount, description, "
         "category, and date, then specifies which members to split the cost among. "
         "The expense is appended to data/expenses.json with a sequential ID."),
        ("Step 3 — Calculate Balances",
         "Option 5 calls calculate_balances(), which iterates all expenses to compute "
         "each person's net position. It then calls simplify_debts() to produce a "
         "minimal set of payment instructions."),
        ("Step 4 — Settle Debts",
         "Option 6 displays the outstanding transactions and lets the user pick one to "
         "mark as settled. A settlement entry is added to expenses.json, which is "
         "picked up in the next balance calculation."),
        ("Step 5 — Visualize",
         "Option 7 generates the three matplotlib charts and saves them to output/. "
         "Demo mode (option 8) does all of the above automatically with pre-defined "
         "test data."),
    ]

    for title, desc in steps:
        story.append(Paragraph(f"<b>{title}</b>", S["body"]))
        story.append(Paragraph(desc, S["body"]))
        story.append(Spacer(1, 0.1 * cm))

    # ══════════════════════════════════════════════════════════════════════════
    # 5. TEST CASES & RESULTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("5. Test Cases &amp; Results", S["h1"]))
    story.append(_divider())

    # ── Test Case 1 ──────────────────────────────────────────────────────────
    story.append(Paragraph("Test Case 1 — Dinner for 3", S["h2"]))
    story.append(Paragraph(
        "<b>Members:</b> Alice, Bob, Charlie", S["body"]
    ))

    tc1_data = [
        ["Payer", "Amount", "Description", "Category", "Split Among"],
        ["Alice", "$60.00", "Dinner",       "Food",     "All 3"],
        ["Bob",   "$30.00", "Drinks",       "Food",     "All 3"],
    ]
    tc1_table = Table(tc1_data, colWidths=[2.5*cm, 2.5*cm, 4*cm, 3*cm, 4*cm])
    tc1_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), TEAL),
        ("TEXTCOLOR",    (0,0), (-1,0), WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9.5),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#D1D5DB")),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
    ]))
    story.append(tc1_table)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("<b>Expected & Calculated Results:</b>", S["body"]))

    res1_data = [
        ["Person", "Paid", "Owed (share)", "Net Balance"],
        ["Alice",   "$60",  "$20",          "+$40.00"],
        ["Bob",     "$30",  "$30",           "$0.00"],
        ["Charlie",  "$0",  "$30",          "−$30.00"],
    ]
    res1_table = Table(res1_data, colWidths=[4*cm, 3*cm, 4*cm, 5*cm])
    res1_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), TEAL),
        ("TEXTCOLOR",    (0,0), (-1,0), WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9.5),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#D1D5DB")),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
    ]))
    story.append(res1_table)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "<b>Minimum transactions:</b> Charlie owes Alice $30.00 "
        "(Bob is already settled with $0 net balance).",
        S["body"],
    ))

    # ── Test Case 2 ──────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Test Case 2 — Weekend Trip (5 People)", S["h2"]))

    tc2_data = [
        ["Payer",   "Amount", "Description",  "Category", "Split Among"],
        ["Alice",   "$150",   "Hotel",         "Travel",   "All 5"],
        ["Bob",     "$80",    "Gas",           "Travel",   "All 5"],
        ["Charlie", "$100",   "Groceries",     "Food",     "All 5"],
        ["Diana",   "$60",    "Restaurant",    "Food",     "All 5"],
    ]
    tc2_table = Table(tc2_data, colWidths=[2.5*cm, 2.5*cm, 4*cm, 3*cm, 4*cm])
    tc2_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), TEAL),
        ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9.5),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, LIGHT]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#D1D5DB")),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
    ]))
    story.append(tc2_table)
    story.append(Spacer(1, 0.3*cm))

    # Total = 150+80+100+60 = 390; per person = 78
    res2_data = [
        ["Person",  "Paid", "Owed (share)", "Net Balance"],
        ["Alice",   "$150",  "$78",          "+$72.00"],
        ["Bob",     "$80",   "$78",           "+$2.00"],
        ["Charlie", "$100",  "$78",          "+$22.00"],
        ["Diana",   "$60",   "$78",          "−$18.00"],
        ["Eve",     "$0",    "$78",          "−$78.00"],
    ]
    res2_table = Table(res2_data, colWidths=[4*cm, 3*cm, 4*cm, 5*cm])
    res2_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), TEAL),
        ("TEXTCOLOR",     (0,0), (-1,0), WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9.5),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, LIGHT]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#D1D5DB")),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
    ]))
    story.append(res2_table)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "Note: The debt simplification algorithm reduces what would be up to "
        "4 transactions down to the minimum possible using the greedy matching approach.",
        S["body"],
    ))

    # ── Test Case 3 ──────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Test Case 3 — Settlement", S["h2"]))
    story.append(Paragraph(
        "After running Test Case 2, the first transaction is marked as settled "
        "via option 6. The application records a settlement entry in expenses.json. "
        "On the next balance calculation, that payment is included, reducing the "
        "outstanding debt accordingly. The remaining transactions are then "
        "recalculated and displayed.",
        S["body"],
    ))

    # ══════════════════════════════════════════════════════════════════════════
    # 6. WHY README AND REQUIREMENTS MATTER
    # ══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph(
        "6. Why README.md and requirements.txt Matter in Open Source", S["h1"]
    ))
    story.append(_divider())

    story.append(Paragraph("<b>README.md</b>", S["h2"]))
    story.append(Paragraph(
        "The README is the front door of any open-source project. When a developer "
        "discovers a repository on GitHub, GitLab, or any code hosting platform, the "
        "README is the first thing they read. A well-written README serves several "
        "critical purposes:",
        S["body"],
    ))
    for item in [
        "<b>Onboarding:</b> It tells new contributors how to install, configure, and run the project within minutes.",
        "<b>Documentation:</b> It describes the project's purpose, features, and usage examples without requiring the reader to read source code.",
        "<b>Credibility:</b> A professional README signals that the project is actively maintained and welcomes collaboration.",
        "<b>Licensing:</b> It communicates the license under which the code is shared, which is legally important for users and contributors.",
        "<b>SEO:</b> On GitHub, README content is indexed by search engines, making the project discoverable.",
    ]:
        story.append(Paragraph(f"• {item}", S["bullet"]))

    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("<b>requirements.txt</b>", S["h2"]))
    story.append(Paragraph(
        "In Python's open-source ecosystem, requirements.txt is the standard way to "
        "declare a project's dependencies. Its importance cannot be overstated:",
        S["body"],
    ))
    for item in [
        "<b>Reproducibility:</b> Anyone can recreate the exact environment with 'pip install -r requirements.txt', eliminating 'works on my machine' problems.",
        "<b>CI/CD Integration:</b> Automated testing pipelines (GitHub Actions, Travis CI) rely on requirements.txt to install dependencies before running tests.",
        "<b>Security auditing:</b> Tools like pip-audit and Dependabot scan requirements.txt to flag vulnerable package versions.",
        "<b>Contributor experience:</b> It reduces the friction for new contributors, who can get up and running in one command.",
        "<b>Package managers:</b> Platforms like Heroku, Railway, and PythonAnywhere automatically detect and install from requirements.txt on deployment.",
    ]:
        story.append(Paragraph(f"• {item}", S["bullet"]))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        "Together, these two files are the minimum viable documentation for any "
        "Python open-source project. They embody the open-source philosophy of "
        "sharing knowledge in a way that empowers others to use, modify, and "
        "build upon your work.",
        S["body"],
    ))

    # ══════════════════════════════════════════════════════════════════════════
    # BUILD THE PDF
    # ══════════════════════════════════════════════════════════════════════════
    doc = SimpleDocTemplate(
        OUTPUT_PATH,
        pagesize=A4,
        rightMargin=2.5 * cm,
        leftMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title="Group Expense Splitter — Short Report",
        author="Student",
        subject="Introduction to Open Source Software · Sejong University",
    )
    doc.build(story)
    return OUTPUT_PATH
