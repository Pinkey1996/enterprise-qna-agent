"""Coding specialist: return safe starter code for analysis tasks.

This agent returns reproducible example code (pandas) that a developer can
run locally. The API deliberately does not execute arbitrary code for
safety in the assessment environment.
"""

from core.logger import get_logger

logger = get_logger(__name__)


def generate_code_response(question: str) -> str:
    q = question.lower()
    logger.info("Generating code response for question: %s", question)

    if "plot" in q or "chart" in q or "visual" in q:
        return (
            "```python\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "sales = pd.read_csv('datasets/sales.csv')\n"
            "summary = sales.groupby('Product_ID')['Revenue'].sum().sort_values(ascending=False).head()\n"
            "summary.plot(kind='bar')\n"
            "plt.title('Top product revenue')\n"
            "plt.xlabel('Product ID')\n"
            "plt.ylabel('Revenue')\n"
            "plt.tight_layout()\n"
            "plt.show()\n"
            "```\n"
            "\n\nThis starter code creates a revenue chart using pandas and matplotlib."
        )
    if "inventory" in q or "stock" in q:
        return (
            "```python\n"
            "import pandas as pd\n"
            "inventory = pd.read_csv('datasets/inventory.csv')\n"
            "products = pd.read_csv('datasets/products.csv')\n"
            "report = inventory.merge(products, on='Product_ID')\n"
            "report = report[['Product_ID', 'Product_Name', 'Warehouse', 'Available_Stock', 'Reorder_Level']]\n"
            "print(report.head(20))\n"
            "```\n"
            "\n\nThis starter code loads inventory and product data for stock analysis."
        )
    if "campaign" in q or "budget" in q:
        return (
            "```python\n"
            "import pandas as pd\n"
            "campaigns = pd.read_csv('datasets/campaigns.csv')\n"
            "products = pd.read_csv('datasets/products.csv')\n"
            "report = campaigns.merge(products, on='Product_ID')\n"
            "print(report[['Campaign_Name', 'Product_Name', 'Budget', 'Start_Date', 'End_Date']].head())\n"
            "```\n"
            "\n\nThis starter code compares campaign budgets with product details."
        )
    if any(term in q for term in ("customer", "loyalty", "purchase")):
        return (
            "```python\n"
            "import pandas as pd\n"
            "customers = pd.read_csv('datasets/customers.csv')\n"
            "sales = pd.read_csv('datasets/sales.csv')\n"
            "report = sales.merge(customers, on='Customer_ID')\n"
            "print(report.groupby('Loyalty_Level')['Revenue'].sum().sort_values(ascending=False))\n"
            "```\n"
            "\n\nThis starter code joins sales and customer data to analyse loyalty performance."
        )
    return (
        "```python\n"
        "import pandas as pd\n"
        "sales = pd.read_csv('datasets/sales.csv')\n"
        "print(sales.groupby('Product_ID')['Revenue'].sum().sort_values(ascending=False).head())\n"
        "```\n"
        "\n\nThis is a safe starter analysis for your request; code execution is intentionally disabled in the API."
    )
