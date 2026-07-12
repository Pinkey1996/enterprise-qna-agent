import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agents.supervisor import answer
from tools.sql_guard import validate_sql


class PrototypeTests(unittest.TestCase):
    def test_structured_question_returns_table_and_sql(self):
        result = answer("Show top 5 products by revenue")
        self.assertEqual(result["intent"], "structured")
        self.assertIn("| Product Name", result["answer"])
        self.assertTrue(result["sql"].startswith("SELECT"))

    def test_document_question_has_citation(self):
        result = answer("Why is there a product recall?")
        self.assertEqual(result["intent"], "unstructured")
        self.assertIn("product_recall.pdf", result["sources"])

    def test_sql_guard_rejects_writes(self):
        with self.assertRaises(ValueError):
            validate_sql("DROP TABLE sales")

    def test_hybrid_question_has_sql_and_citations(self):
        result = answer("Why did Corona sales change?", "hybrid-test")
        self.assertEqual(result["intent"], "hybrid")
        self.assertTrue(result["sql"])
        self.assertTrue(result["sources"])
        self.assertTrue(result["validation"]["valid"])

    def test_alias_and_typo_are_normalized(self):
        result = answer("Show bud revanue", "normalization-test")
        self.assertEqual(result["intent"], "structured")
        self.assertIn("Budweiser", result["answer"])

    def test_code_request_is_not_captured_by_sql(self):
        result = answer("Give me Python code for a revenue chart")
        self.assertEqual(result["intent"], "coding")
        self.assertEqual(result["agents_executed"], ["intent_classifier", "coding_agent"])

    def test_code_responses_vary_by_topic(self):
        revenue_chart = answer("Generate Python code to plot revenue by product")
        self.assertEqual(revenue_chart["intent"], "coding")
        self.assertIn("matplotlib", revenue_chart["answer"])

        inventory_script = answer("Write Python code to analyse inventory stock")
        self.assertEqual(inventory_script["intent"], "coding")
        self.assertIn("inventory.csv", inventory_script["answer"])
        self.assertNotEqual(revenue_chart["answer"], inventory_script["answer"])

    def test_document_filter_retries_when_no_evidence(self):
        result = answer("Why is there a product recall?", document_filters={"tags": ["nonexistent"]})
        self.assertEqual(result["retry_count"], 1)
        self.assertIn("product_recall.pdf", result["sources"])

    def test_hierarchy_fallback_is_explained(self):
        result = answer("Show sales by country")
        self.assertIn("granularity is unavailable", result["answer"])


if __name__ == "__main__":
    unittest.main()
