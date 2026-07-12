import unittest

from graph.nodes.sql_node import generate_sql
from tools.sql_guard import validate_sql


class SqlGenerationTests(unittest.TestCase):
    def test_top_products_sql_is_read_only(self):
        query = generate_sql("Show top 5 products by revenue")
        self.assertTrue(validate_sql(query))
        self.assertIn("products", query)


if __name__ == "__main__":
    unittest.main()
