"""Lightweight semantic normalisation for common enterprise-business language."""

import re


ALIASES = {
    "bud": "budweiser",
    "bud beer": "budweiser",
    "corona beer": "corona",
    "stock": "inventory",
    "turnover": "revenue",
    "income": "revenue",
    "ventas": "sales",
    "ingresos": "revenue",
    "inventario": "inventory",
    "ventas de cerveza": "beer sales",
    "revenu": "revenue",
    "gmv": "revenue",
    "qty": "quantity",
    "m-o-m": "month over month",
    "y-o-y": "year over year",
    "बिक्री": "sales",
    "राजस्व": "revenue",
    "स्टॉक": "inventory",
}

TYPO_FIXES = {"revanue": "revenue", "invntory": "inventory", "prodcut": "product", "custmer": "customer"}


def normalize(question: str) -> str:
    text = question.lower().strip()
    for typo, corrected in TYPO_FIXES.items():
        text = re.sub(rf"\b{re.escape(typo)}\b", corrected, text)
    for alias, canonical in ALIASES.items():
        text = re.sub(rf"\b{re.escape(alias)}\b", canonical, text)
    return text
