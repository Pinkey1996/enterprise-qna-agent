import pandas as pd
import numpy as np
from faker import Faker
from pathlib import Path
import random
from datetime import datetime, timedelta
from core.logger import get_logger

logger = get_logger(__name__)


fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
logger.info("Base dir: %s", BASE_DIR)

DATASET_DIR = BASE_DIR / "datasets"
logger.info("Dataset dir: %s", DATASET_DIR)
DATASET_DIR.mkdir(exist_ok=True)


products = [
    ("P001", "Corona Extra", "Beer", "Corona", 180),
    ("P002", "Budweiser Premium", "Beer", "Budweiser", 170),
    ("P003", "Hoegaarden White", "Wheat Beer", "Hoegaarden", 220),
    ("P004", "Stella Artois", "Premium Beer", "Stella", 240),
    ("P005", "Beck's Ice", "Lager", "Beck's", 165),
    ("P006", "King Cobra", "Strong Beer", "King Cobra", 160),
    ("P007", "Bud Light", "Light Beer", "Budweiser", 150),
    ("P008", "Michelob Ultra", "Low Carb", "Michelob", 250),
    ("P009", "Leffe Blonde", "Belgian Beer", "Leffe", 280),
    ("P010", "Goose Island IPA", "Craft Beer", "Goose Island", 300)
]


suppliers = [
    ("SUP001", "Malt India Ltd", "India"),
    ("SUP002", "Hop Farms Pvt Ltd", "India"),
    ("SUP003", "Euro Glass Works", "Germany"),
    ("SUP004", "Fresh Grain Corp", "Australia"),
    ("SUP005", "Premium Packaging", "India")
]


stores = [
    ("S001", "Bangalore Central", "Bangalore", "South"),
    ("S002", "Hyderabad City", "Hyderabad", "South"),
    ("S003", "Mumbai Downtown", "Mumbai", "West"),
    ("S004", "Delhi Plaza", "Delhi", "North"),
    ("S005", "Kolkata Mall", "Kolkata", "East"),
    ("S006", "Chennai Hub", "Chennai", "South"),
    ("S007", "Pune Retail", "Pune", "West"),
    ("S008", "Ahmedabad Market", "Ahmedabad", "West")
]

products_df = pd.DataFrame(
    products,
    columns=[
        "Product_ID",
        "Product_Name",
        "Category",
        "Brand",
        "Unit_Price"
    ]
)

logger.info("Writing products to %s", DATASET_DIR / "products.csv")
products_df.to_csv(
    DATASET_DIR / "products.csv",
    index=False
)


suppliers_df = pd.DataFrame(
    suppliers,
    columns=[
        "Supplier_ID",
        "Supplier_Name",
        "Country"
    ]
)

suppliers_df.to_csv(
    DATASET_DIR / "suppliers.csv",
    index=False
)


stores_df = pd.DataFrame(
    stores,
    columns=[
        "Store_ID",
        "Store_Name",
        "City",
        "Region"
    ]
)

stores_df.to_csv(
    DATASET_DIR / "stores.csv",
    index=False
)



# ==========================
# Generate Customers
# ==========================

loyalty_levels = [
    "Silver",
    "Gold",
    "Platinum"
]

customers = []

for i in range(1, 501):

    customers.append({

        "Customer_ID": f"CUST{i:04d}",

        "Customer_Name": fake.name(),

        "Age": random.randint(21, 65),

        "Gender": random.choice(["Male", "Female"]),

        "City": fake.city(),

        "Loyalty_Level": random.choice(loyalty_levels)

    })

customers_df = pd.DataFrame(customers)

customers_df.to_csv(
    DATASET_DIR / "customers.csv",
    index=False
)


# ==========================
# Generate Employees
# ==========================

departments = [

    "Sales",

    "Marketing",

    "Finance",

    "Supply Chain",

    "Operations"

]

designations = [

    "Manager",

    "Executive",

    "Analyst"

]

employees = []

for i in range(1, 101):

    employees.append({

        "Employee_ID": f"EMP{i:03d}",

        "Employee_Name": fake.name(),

        "Department": random.choice(departments),

        "Store_ID": random.choice(stores_df["Store_ID"]),

        "Designation": random.choice(designations)

    })

employees_df = pd.DataFrame(employees)

employees_df.to_csv(
    DATASET_DIR / "employees.csv",
    index=False
)


campaign_names = [

    "Summer Splash",

    "IPL Bonanza",

    "Festival Cheers",

    "Winter Nights",

    "Weekend Happy Hours"

]

campaigns = []

for i, name in enumerate(campaign_names):

    campaigns.append({

        "Campaign_ID": f"CAMP{i+1:03d}",

        "Campaign_Name": name,

        "Product_ID": random.choice(products_df["Product_ID"]),

        "Budget": random.randint(200000, 1000000),

        "Start_Date": "2025-01-01",

        "End_Date": "2025-03-31"

    })

campaign_df = pd.DataFrame(campaigns)

campaign_df.to_csv(
    DATASET_DIR / "campaigns.csv",
    index=False
)


warehouses = [

    "WH-Bangalore",

    "WH-Hyderabad",

    "WH-Mumbai"

]

inventory = []

for i in range(1, 201):

    inventory.append({

        "Inventory_ID": f"INV{i:04d}",

        "Warehouse": random.choice(warehouses),

        "Product_ID": random.choice(products_df["Product_ID"]),

        "Available_Stock": random.randint(200, 5000),

        "Reorder_Level": random.randint(100, 500),

        "Last_Updated": fake.date_this_year()

    })

inventory_df = pd.DataFrame(inventory)

inventory_df.to_csv(
    DATASET_DIR / "inventory.csv",
    index=False
)

sales = []

payment_modes = [

    "Cash",

    "Card",

    "UPI"

]

start_date = datetime(2024, 1, 1)

for i in range(1, 10001):

    product = products_df.sample(1).iloc[0]

    qty = random.randint(1, 12)

    discount = random.choice([0, 5, 10, 15])

    revenue = qty * product["Unit_Price"] * (1 - discount / 100)

    sales.append({

        "Sale_ID": f"SALE{i:06d}",

        "Date": start_date + timedelta(days=random.randint(0, 730)),

        "Store_ID": random.choice(stores_df["Store_ID"]),

        "Customer_ID": random.choice(customers_df["Customer_ID"]),

        "Product_ID": product["Product_ID"],

        "Quantity": qty,

        "Discount": discount,

        "Revenue": round(revenue, 2),

        "Payment_Mode": random.choice(payment_modes)

    })

sales_df = pd.DataFrame(sales)

sales_df.to_csv(
    DATASET_DIR / "sales.csv",
    index=False
)