"""SQL agent: map simple business questions to deterministic SQL.

The SQL agent supports a small set of templated analytical queries used
in the assessment (top products, inventory, campaigns, temporal trends,
etc.). It returns markdown tables and the executed SQL for transparency.
"""

import re

from core.logger import get_logger
from tools.sql_tool import execute_query

logger = get_logger(__name__)


def _quoted_entity(question: str) -> str | None:
    match = re.search(r"(?:for|of|by)\s+([A-Za-z][A-Za-z0-9 _-]{1,40}?)(?:\s+(?:in|during|from|by)|[?.,]|$)", question, re.I)
    return match.group(1).strip() if match else None


def generate_sql(question: str) -> str:
    q = question.lower()
    logger.info("Generating SQL for question: %s", question)
    if any(phrase in q for phrase in ("month over month", "mom", "monthly trend", "by month")):
        return "WITH monthly AS (SELECT substr(Date, 1, 7) AS month, SUM(Revenue) AS revenue, SUM(Quantity) AS units_sold FROM sales GROUP BY month) SELECT month, ROUND(revenue, 2) AS revenue, units_sold, ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS mom_revenue_pct FROM monthly ORDER BY month"
    if any(phrase in q for phrase in ("year over year", "yoy", "by year", "annual trend")):
        return "WITH yearly AS (SELECT substr(Date, 1, 4) AS year, SUM(Revenue) AS revenue, SUM(Quantity) AS units_sold FROM sales GROUP BY year) SELECT year, ROUND(revenue, 2) AS revenue, units_sold, ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year)) / NULLIF(LAG(revenue) OVER (ORDER BY year), 0), 2) AS yoy_revenue_pct FROM yearly ORDER BY year"
    year = re.search(r"\b(2024|2025)\b", q)
    if year and any(word in q for word in ("sales", "revenue")):
        return f"SELECT p.Brand, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN products p ON s.Product_ID = p.Product_ID WHERE substr(s.Date, 1, 4) = '{year.group(1)}' GROUP BY p.Brand ORDER BY revenue DESC"
    if "metadata" in q or "available" in q and "data" in q:
        return "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    if "inventory" in q or "stock" in q:
        return "SELECT p.Product_Name, i.Warehouse, i.Available_Stock, i.Reorder_Level FROM inventory i JOIN products p ON i.Product_ID = p.Product_ID ORDER BY i.Available_Stock ASC LIMIT 10"
    if "campaign" in q or "budget" in q:
        return "SELECT c.Campaign_Name, p.Product_Name, ROUND(c.Budget, 2) AS campaign_budget, c.Start_Date, c.End_Date FROM campaigns c JOIN products p ON c.Product_ID = p.Product_ID ORDER BY c.Budget DESC"
    if "customer" in q:
        return "SELECT Loyalty_Level, COUNT(*) AS customer_count FROM customers GROUP BY Loyalty_Level ORDER BY customer_count DESC"
    if "supplier" in q:
        return "SELECT Supplier_Name, Country FROM suppliers ORDER BY Supplier_Name"
    if "employee" in q:
        return "SELECT Department, Designation, COUNT(*) AS employee_count FROM employees GROUP BY Department, Designation ORDER BY employee_count DESC"
    if "top" in q and any(word in q for word in ("product", "brand", "revenue", "sales")):
        return "SELECT p.Product_Name, p.Brand, ROUND(SUM(s.Revenue), 2) AS revenue FROM sales s JOIN products p ON s.Product_ID = p.Product_ID GROUP BY p.Product_ID, p.Product_Name, p.Brand ORDER BY revenue DESC LIMIT 5"
    if "store" in q and any(word in q for word in ("sales", "revenue")):
        return "SELECT st.Store_Name, st.Region, ROUND(SUM(s.Revenue), 2) AS revenue FROM sales s JOIN stores st ON s.Store_ID = st.Store_ID GROUP BY st.Store_ID, st.Store_Name, st.Region ORDER BY revenue DESC LIMIT 10"
    if "region" in q and any(word in q for word in ("sales", "revenue")):
        return "SELECT st.Region, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN stores st ON s.Store_ID = st.Store_ID GROUP BY st.Region ORDER BY revenue DESC"
    if "city" in q and any(word in q for word in ("sales", "revenue")):
        return "SELECT st.City, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN stores st ON s.Store_ID = st.Store_ID GROUP BY st.City ORDER BY revenue DESC"
    if "brand" in q and any(word in q for word in ("sales", "revenue")):
        return "SELECT p.Brand, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN products p ON s.Product_ID = p.Product_ID GROUP BY p.Brand ORDER BY revenue DESC"
    if any(word in q for word in ("country", "continent", "district")) and any(word in q for word in ("sales", "revenue")):
        raise ValueError("That granularity is unavailable. Try the supported hierarchy: brand -> product, or region -> city -> store.")
    product = re.search(r"\b(budweiser|corona|stella|hoegaarden|goose island|leffe|michelob|beck)\b", q)
    if product and any(word in q for word in ("sales", "revenue", "why", "product")):
        return f"SELECT p.Product_Name, p.Brand, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN products p ON s.Product_ID = p.Product_ID WHERE lower(p.Product_Name) LIKE '%{product.group(1)}%' OR lower(p.Brand) LIKE '%{product.group(1)}%' GROUP BY p.Product_ID, p.Product_Name, p.Brand ORDER BY revenue DESC"
    if any(word in q for word in ("sales", "revenue", "product", "customer", "campaign")):
        return "SELECT p.Product_Name, ROUND(SUM(s.Revenue), 2) AS revenue, SUM(s.Quantity) AS units_sold FROM sales s JOIN products p ON s.Product_ID = p.Product_ID GROUP BY p.Product_ID, p.Product_Name ORDER BY revenue DESC LIMIT 10"
    raise ValueError("I need a supported KPI such as sales, revenue, inventory, customer, product, store, or campaign.")


def answer_from_sql(question: str) -> tuple[str, str, list[dict]]:
    sql = generate_sql(question)
    logger.info("Executing SQL: %s", sql)
    rows = execute_query(sql)
    logger.info("SQL returned %d rows", len(rows) if rows else 0)
    if not rows:
        return "No matching records were found.", sql, rows
    headers = list(rows[0])
    display_headers = {
        "revenue": "Revenue (INR)", "units_sold": "Units sold", "Quantity": "Units sold",
        "mom_revenue_pct": "MoM revenue (%)", "yoy_revenue_pct": "YoY revenue (%)",
    }
    labels = [display_headers.get(header, header.replace("_", " ").title()) for header in headers]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    lines[0] = "| " + " | ".join(labels) + " |"
    lines.extend("| " + " | ".join(str(row.get(header, "")) for header in headers) + " |" for row in rows[:10])
    return "\n".join(lines), sql, rows
