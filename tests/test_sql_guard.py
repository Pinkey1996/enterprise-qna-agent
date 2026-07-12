import unittest

from tools.sql_guard import validate_sql


class SqlGuardTests(unittest.TestCase):
    def test_select_is_allowed(self):
        self.assertTrue(validate_sql("SELECT * FROM sales"))

    def test_drop_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_sql("DROP TABLE sales")


if __name__ == "__main__":
    unittest.main()
