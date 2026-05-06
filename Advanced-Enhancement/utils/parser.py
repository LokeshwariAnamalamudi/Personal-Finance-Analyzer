import pandas as pd
import numpy as np
import re

# ── Known bank column signatures ──────────────────────────────────────────────
BANK_SIGNATURES = {
    "Chase": {
        "required": ["Transaction Date", "Description", "Amount"],
        "date": "Transaction Date", "description": "Description",
        "amount": "Amount", "split": False,
    },
    "Bank of America": {
        "required": ["Date", "Description", "Amount"],
        "date": "Date", "description": "Description",
        "amount": "Amount", "split": False,
    },
    "Wells Fargo": {
        "required": ["Date", "Description", "Deposits", "Withdrawals"],
        "date": "Date", "description": "Description",
        "debit": "Withdrawals", "credit": "Deposits", "split": True,
    },
    "Citi": {
        "required": ["Date", "Description", "Debit", "Credit"],
        "date": "Date", "description": "Description",
        "debit": "Debit", "credit": "Credit", "split": True,
    },
    "Capital One": {
        "required": ["Transaction Date", "Description", "Debit", "Credit"],
        "date": "Transaction Date", "description": "Description",
        "debit": "Debit", "credit": "Credit", "split": True,
    },
}

DATE_ALIASES   = ["date", "transaction date", "post date", "posting date", "trans date"]
DESC_ALIASES   = ["description", "memo", "payee", "narrative", "details",
                  "particulars", "merchant", "name", "reference"]
AMOUNT_ALIASES = ["amount", "transaction amount", "net amount", "value"]
DEBIT_ALIASES  = ["debit", "withdrawal", "withdrawals", "dr", "debit amount", "payment out"]
CREDIT_ALIASES = ["credit", "deposit", "deposits", "cr", "credit amount", "payment in"]


def _normalize_col(name: str) -> str:
    return name.strip().lower().replace("_", " ")


def detect_bank(df: pd.DataFrame) -> str:
    cols_lower = [c.strip().lower() for c in df.columns]
    for bank, sig in BANK_SIGNATURES.items():
        required_lower = [r.lower() for r in sig["required"]]
        if all(r in cols_lower for r in required_lower):
            return bank
    return "Generic"


def _find_col(df: pd.DataFrame, aliases: list):
    for col in df.columns:
        if _normalize_col(col) in aliases:
            return col
    return None


def _clean_amount(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.replace(r"[\$,]", "", regex=True)
    s = s.str.replace(r"\((.+)\)", r"-\1", regex=True)
    return pd.to_numeric(s, errors="coerce").fillna(0.0)


def parse_bank_statement(df: pd.DataFrame):
    bank = detect_bank(df)

    if bank != "Generic":
        sig = BANK_SIGNATURES[bank]
        date_col = next(c for c in df.columns if c.lower() == sig["date"].lower())
        desc_col = next(c for c in df.columns if c.lower() == sig["description"].lower())

        if sig["split"]:
            debit_col  = next(c for c in df.columns if c.lower() == sig["debit"].lower())
            credit_col = next(c for c in df.columns if c.lower() == sig["credit"].lower())
            amount = _clean_amount(df[credit_col]) - _clean_amount(df[debit_col])
        else:
            amt_col = next(c for c in df.columns if c.lower() == sig["amount"].lower())
            amount  = _clean_amount(df[amt_col])
    else:
        date_col   = _find_col(df, DATE_ALIASES)
        desc_col   = _find_col(df, DESC_ALIASES)
        debit_col  = _find_col(df, DEBIT_ALIASES)
        credit_col = _find_col(df, CREDIT_ALIASES)
        amt_col    = _find_col(df, AMOUNT_ALIASES)

        if debit_col and credit_col:
            amount = _clean_amount(df[credit_col]) - _clean_amount(df[debit_col])
        elif amt_col:
            amount = _clean_amount(df[amt_col])
        else:
            raise ValueError("Could not find an amount column in your file.")

        if not date_col:
            raise ValueError("Could not find a date column in your file.")
        if not desc_col:
            raise ValueError("Could not find a description column in your file.")

    out = pd.DataFrame()
    out["Date"] = pd.to_datetime(df[date_col], errors="coerce")
    out["Description"] = df[desc_col].astype(str).str.strip()
    out["Amount"]      = amount
    out["Type"]        = np.where(out["Amount"] >= 0, "Income", "Expense")
    out["Amount"]      = out["Amount"].abs()
    out = out.dropna(subset=["Date"]).reset_index(drop=True)
    return out, bank