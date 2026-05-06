# 💰 Personal Finance Analyzer

> A beautifully designed web app that analyzes your bank statements and delivers personalized spending intelligence — instantly.

🔗 **Live App:** [finance-analyzer-loki.streamlit.app](https://finance-analyzer-loki.streamlit.app)

🚀 Advanced App: [finance-analyzer-advanced-loki.streamlit.app](https://finance-analyzer-advanced-loki.streamlit.app)
---

## 📌 Problem Statement

Managing personal finances is harder than ever in a world of digital payments. Unlike cash, digital transactions are invisible — and most people only realize they've overspent when it's too late.

Existing apps like Mint require direct bank access, raising privacy concerns. This project builds a **simple, privacy-friendly Personal Finance Analyzer** where users upload their bank statement and instantly understand where their money is going.

---

## ✨ Features

- 📂 **Multi-format Upload** — Supports CSV, Excel (.xlsx) and PDF bank statements
- 📊 **Spending Breakdown** — Visual bar charts by category
- 📅 **Day of Week Patterns** — Discover which days you spend the most
- 🔁 **Month vs Month Comparison** — Upload two months and compare side by side
- 🎯 **Budget Sliders** — Set custom limits per category
- 💍 **Savings Goal Tracker** — Animated ring showing progress toward your goal
- 🃏 **Smart Recommendations** — Creative tile cards showing next month's action plan
- 🎨 **Premium Dark UI** — Animated background, floating icons, counting stats widget

---

## 🛠️ Built With

| Tool | Purpose |
|------|---------|
| Python | Core language |
| Streamlit | Web app framework |
| Pandas | Data processing |
| Plotly | Interactive charts |
| PDFPlumber | PDF parsing |
| HTML/CSS/JS | Custom UI & animations |

---

## 🚀 How to Run Locally

```bash
# Clone the repo
git clone https://github.com/LokeshwariAnamalamudi/Personal-Finance-Analyzer.git
cd Personal-Finance-Analyzer

# Install dependencies
pip install -r requirements.txt

# Run the app
python -m streamlit run app.py
```

---

## 📁 File Format

Your CSV/Excel file should have these columns:

| Date | Type | Category | Amount |
|------|------|----------|--------|
| 2024-03-01 | Income | Salary | 4500 |
| 2024-03-02 | Expense | Food & Drink | 45 |

Supported categories: `Food & Drink`, `Rent`, `Travel`, `Entertainment`, `Shopping`, `Utilities`, `Health & Fitness`, `Other`

---

## 👩‍💻 Author

**Lokeshwari Anamalamudi**
- GitHub: [@LokeshwariAnamalamudi](https://github.com/LokeshwariAnamalamudi)

---

⭐ If you found this useful, consider giving it a star!
