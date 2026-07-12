import sqlite3
import pandas as pd
from pathlib import Path
from core.logger import get_logger

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "datasets"

DATABASE_DIR = BASE_DIR / "database"

DATABASE_DIR.mkdir(exist_ok=True)

DB_PATH = DATABASE_DIR / "enterprise.db"


conn = sqlite3.connect(DB_PATH)

products = pd.read_csv(DATASET_DIR / "products.csv")

stores = pd.read_csv(DATASET_DIR / "stores.csv")

customers = pd.read_csv(DATASET_DIR / "customers.csv")

suppliers = pd.read_csv(DATASET_DIR / "suppliers.csv")

inventory = pd.read_csv(DATASET_DIR / "inventory.csv")

campaigns = pd.read_csv(DATASET_DIR / "campaigns.csv")

employees = pd.read_csv(DATASET_DIR / "employees.csv")

sales = pd.read_csv(DATASET_DIR / "sales.csv")



products.to_sql(
    "Products",
    conn,
    if_exists="replace",
    index=False
)

stores.to_sql(
    "Stores",
    conn,
    if_exists="replace",
    index=False
)

customers.to_sql(
    "Customers",
    conn,
    if_exists="replace",
    index=False
)

suppliers.to_sql(
    "Suppliers",
    conn,
    if_exists="replace",
    index=False
)

inventory.to_sql(
    "Inventory",
    conn,
    if_exists="replace",
    index=False
)

campaigns.to_sql(
    "Campaigns",
    conn,
    if_exists="replace",
    index=False
)

employees.to_sql(
    "Employees",
    conn,
    if_exists="replace",
    index=False
)

sales.to_sql(
    "Sales",
    conn,
    if_exists="replace",
    index=False
)


cursor = conn.cursor()

cursor.execute(
"""
CREATE INDEX IF NOT EXISTS idx_sales_product
ON Sales(Product_ID);
"""
)

cursor.execute(
"""
CREATE INDEX IF NOT EXISTS idx_sales_store
ON Sales(Store_ID);
"""
)

cursor.execute(
"""
CREATE INDEX IF NOT EXISTS idx_sales_customer
ON Sales(Customer_ID);
"""
)

cursor.execute(
"""
CREATE INDEX IF NOT EXISTS idx_sales_date
ON Sales(Date);
"""
)

conn.commit()


tables = pd.read_sql(
"""
SELECT name
FROM sqlite_master
WHERE type='table';
""",
conn
)

logger.info("Database tables: %s", tables)


query = """
SELECT
    Product_ID,
    SUM(Revenue) AS Revenue
FROM Sales
GROUP BY Product_ID
ORDER BY Revenue DESC
LIMIT 5;
"""

result = pd.read_sql(query, conn)

logger.info("Top products by revenue:\n%s", result)


conn.close()

logger.info("Database created successfully: %s", DB_PATH)