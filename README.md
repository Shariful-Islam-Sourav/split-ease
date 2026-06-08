# Group Expense Splitter

A lightweight, fully-featured **command-line group expense tracking tool** built in Python — inspired by Splitwise. Track shared expenses, calculate who owes whom, and generate beautiful charts — all from your terminal.

---

## 📋 Features

- ➕ **Add group members** — stored persistently in `data/members.json`
- 💸 **Log expenses** — payer, amount, description, category, date, split participants
- ⚖️ **Balance calculation** — net balance per person (paid − share owed)
- 🔁 **Debt simplification** — greedy algorithm produces the *minimum* number of transactions to settle all debts
- ✅ **Settle debts** — mark individual transactions as paid
- 📊 **Auto-generated charts** — 3 matplotlib PNGs saved to `output/`
- 🚀 **Demo mode** — pre-loads all 3 test cases and generates charts in one step
- 📄 **PDF report** — generates `short_report.pdf` via reportlab
- 💾 **JSON persistence** — all data stored in human-readable `data/*.json` files

---

## 🗂️ Project Structure

```
group-expense-splitter/
├── main.py                # CLI entry point (menu-driven)
├── expense_tracker.py     # Core logic: member & expense management
├── debt_calculator.py     # Greedy debt-simplification algorithm
├── visualizer.py          # Matplotlib chart generation
├── report_generator.py    # PDF report via reportlab
├── data/
│   ├── expenses.json      # Persisted expense records
│   └── members.json       # Persisted member list
├── output/
│   ├── paid_per_person.png
│   ├── category_breakdown.png
│   └── net_balances.png
├── README.md
├── requirements.txt
└── LICENSE
```

---

## ⚙️ Installation

**Prerequisites:** Python 3.10 or later

1. **Clone the repository** (or download the source):
   ```bash
   git clone https://github.com/your-username/group-expense-splitter.git
   cd group-expense-splitter
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 How to Run

```bash
python main.py
```

You will see a numbered menu:

```
  1.  Add Member
  2.  View Members
  3.  Add Expense
  4.  View All Expenses
  5.  View Balances & Who Owes Whom
  6.  Settle a Debt
  7.  Generate Charts (save to output/)
  8.  🚀 Run Demo Mode (load test data & generate charts)
  9.  Generate PDF Report
  0.  Exit
```

### Quick start with Demo Mode

Select option **8** to automatically:
- Load 3 pre-defined test cases (5 members, 6 expenses)
- Display net balances and minimum settlement transactions
- Save all 3 charts to `output/`

---

## 📖 Sample Usage

```
▶  Select an option: 5

╭─ Net Balances ─────────────────────────────────────────────╮
│  Person      Net Balance   Status                          │
│  Alice        +$72.00      ✔ Is owed money                 │
│  Charlie      +$22.00      ✔ Is owed money                 │
│  Bob           +$2.00      ✔ Is owed money                 │
│  Diana        -$18.00      ✘ Owes money                    │
│  Eve          -$78.00      ✘ Owes money                    │
╰────────────────────────────────────────────────────────────╯

╭─ Settlement Transactions (Minimum) ────────────────────────╮
│  Eve     owes →  Alice    $72.00                           │
│  Eve     owes →  Charlie  $6.00                            │
│  Diana   owes →  Charlie  $16.00                           │
│  Diana   owes →  Bob      $2.00                            │
╰────────────────────────────────────────────────────────────╯
```

---

## 📊 Output Charts

| Chart | Description |
|---|---|
| `paid_per_person.png` | Bar chart — total amount paid per person |
| `category_breakdown.png` | Pie chart — expense breakdown by category |
| `net_balances.png` | Diverging bar chart — positive = owed, negative = owes |

All charts use the teal (`#0D9488`) color palette and are saved at 150 dpi.

---

## 🧪 Test Cases

### Test Case 1 — Dinner for 3
| Payer | Amount | Description | Split Among |
|---|---|---|---|
| Alice | $60.00 | Dinner | Alice, Bob, Charlie |
| Bob | $30.00 | Drinks | Alice, Bob, Charlie |

**Result:** Charlie owes Alice $30.00 (minimum 1 transaction)

### Test Case 2 — Weekend Trip (5 People)
| Payer | Amount | Description | Split Among |
|---|---|---|---|
| Alice | $150.00 | Hotel | All 5 |
| Bob | $80.00 | Gas | All 5 |
| Charlie | $100.00 | Groceries | All 5 |
| Diana | $60.00 | Restaurant | All 5 |

**Result:** 4 minimum transactions to settle all debts

### Test Case 3 — Settlement
Marks the largest debt from Test Case 2 as settled and recalculates.

---

## 📦 Dependencies

```
matplotlib>=3.7
rich>=13.0
tabulate>=0.9
reportlab>=4.0
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 👤 Author

**Sora B.**  
Sejong University — Introduction to Open Source Software, Semester 4, 2026
