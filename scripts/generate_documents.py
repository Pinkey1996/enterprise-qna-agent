from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from core.logger import get_logger

logger = get_logger(__name__)


BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_DIR = BASE_DIR / "documents"
DOCUMENT_DIR.mkdir(exist_ok=True)

styles = getSampleStyleSheet()


def create_pdf(filename, title, paragraphs):

    file_path = DOCUMENT_DIR / filename

    pdf = SimpleDocTemplate(str(file_path))

    elements = []

    elements.append(
        Paragraph(title, styles["Title"])
    )

    for para in paragraphs:

        elements.append(
            Paragraph(para, styles["BodyText"])
        )

    pdf.build(elements)
    logger.info("Created PDF: %s", file_path)


# ---------------------------------------------------
# Quarterly Sales Report
# ---------------------------------------------------

quarterly_sales = [

"""
Quarter 2 revenue increased by 12% compared to Quarter 1.
South Region delivered the highest overall revenue across all regions.
""",

"""
Corona Extra generated the highest revenue in the South region, while Budweiser Premium
maintained consistent growth across the West region.
""",

"""
Hoegaarden White experienced temporary production delays because Hop Farms Pvt Ltd
could not supply raw materials on time.
""",

"""
Summer Splash campaign improved Corona Extra sales by approximately 15% during Q2.
""",

"""
The company achieved strong profitability due to increased premium product sales and
optimized inventory management.
"""

]

create_pdf(
    "quarterly_sales_report.pdf",
    "Quarterly Sales Report",
    quarterly_sales
)

# ---------------------------------------------------
# Marketing Strategy
# ---------------------------------------------------

marketing_strategy = [

"""
The Summer Splash campaign focused primarily on Corona Extra to increase sales during
the summer season.
""",

"""
Festival Cheers campaign promoted Budweiser Premium across metro cities including
Bangalore, Hyderabad and Mumbai.
""",

"""
Digital marketing channels generated approximately 18 percent higher customer engagement
than traditional campaigns.
""",

"""
Influencer marketing significantly improved brand awareness for Bud Light among young consumers.
""",

"""
Future campaigns will prioritize personalized offers using customer purchase history.
"""

]

create_pdf(
    "marketing_strategy.pdf",
    "Marketing Strategy",
    marketing_strategy
)

# ---------------------------------------------------
# Supply Chain Report
# ---------------------------------------------------

supply_chain = [

"""
Hop Farms Pvt Ltd remained the primary supplier for premium hops used in Corona Extra
and Hoegaarden White.
""",

"""
WH-Bangalore warehouse experienced inventory shortages during April because of delayed shipments.
""",

"""
Procurement lead time improved by 10 percent after onboarding additional suppliers.
""",

"""
Warehouse optimization reduced inventory holding costs and improved stock availability.
""",

"""
Supply chain resilience remains a strategic priority for FY2026.
"""

]

create_pdf(
    "supply_chain_report.pdf",
    "Supply Chain Report",
    supply_chain
)

# ---------------------------------------------------
# Pricing Strategy
# ---------------------------------------------------

pricing_strategy = [

"""
Premium pricing continues for Stella Artois and Goose Island IPA to maintain premium positioning.
""",

"""
Bud Light pricing was reduced by 8 percent during IPL Bonanza promotional campaigns.
""",

"""
Corona Extra pricing remains competitive compared to imported beer brands.
""",

"""
Regional pricing optimization improved profitability in West and South regions.
""",

"""
Future pricing decisions will use AI-driven demand forecasting.
"""

]

create_pdf(
    "pricing_strategy.pdf",
    "Pricing Strategy",
    pricing_strategy
)

# ---------------------------------------------------
# Product Recall
# ---------------------------------------------------

product_recall = [

"""
A quality inspection identified packaging defects in a limited batch of Beck's Ice.
""",

"""
Approximately 1200 units were voluntarily recalled from stores across the South region.
""",

"""
Customer safety remained the highest priority during the recall process.
""",

"""
Warehouse inventory was immediately isolated to prevent further distribution.
""",

"""
No health-related incidents were reported.
"""

]

create_pdf(
    "product_recall.pdf",
    "Product Recall Report",
    product_recall
)

# ---------------------------------------------------
# Customer Feedback
# ---------------------------------------------------

customer_feedback = [

"""
Customers consistently rated Corona Extra highly for taste and freshness.
""",

"""
Budweiser Premium received positive feedback for promotional discounts during Festival Cheers.
""",

"""
Customers requested additional availability of Michelob Ultra in Tier-2 cities.
""",

"""
Overall customer satisfaction improved to 92 percent during the current financial year.
""",

"""
The loyalty program increased repeat purchases among Platinum customers.
"""

]

create_pdf(
    "customer_feedback.pdf",
    "Customer Feedback Analysis",
    customer_feedback
)

# ---------------------------------------------------
# Annual Business Review
# ---------------------------------------------------

annual_review = [

"""
FY2025 delivered record revenue growth driven by premium beer brands.
""",

"""
South region achieved the highest revenue contribution among all business regions.
""",

"""
Corona Extra remained the company's best-selling product throughout the year.
""",

"""
Inventory optimization reduced warehouse operating costs by approximately 9 percent.
""",

"""
AI-driven forecasting and marketing analytics significantly improved business decision making.
"""

]

create_pdf(
    "annual_business_review.pdf",
    "Annual Business Review",
    annual_review
)

# ---------------------------------------------------
# Inventory Policy
# ---------------------------------------------------

inventory_policy = [

"""
Every warehouse must maintain stock above the predefined reorder level.
""",

"""
Inventory audits should be performed every month.
""",

"""
Products approaching expiry should receive promotional discounts.
""",

"""
WH-Bangalore and WH-Hyderabad will maintain emergency safety stock for premium products.
""",

"""
AI-based inventory forecasting will be used to minimize stock-outs.
"""

]

create_pdf(
    "inventory_policy.pdf",
    "Inventory Management Policy",
    inventory_policy
)

logger.info("All enterprise business documents generated successfully")