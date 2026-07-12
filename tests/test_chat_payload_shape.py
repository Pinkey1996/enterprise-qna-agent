import unittest
from fastapi.testclient import TestClient
from app import app


class ChatPayloadShapeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_sample_payload_returns_expected_shape(self) -> None:
        payload = {
            "document_tags": [],
            "messages": [
                {"content": "You are an assistant.", "role": "system"},
                {"content": "Show top 5 products by revenue", "role": "user"}
            ],
            "session_id": "demo",
        }
        resp = self.client.post("/chat", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # required top-level keys
        for key in ("session_id", "intent", "agents_executed", "sources", "assumptions", "answer", "validation", "follow_up_suggestions", "confidence", "history_messages", "evaluator"):
            self.assertIn(key, data)
        # session id should be preserved
        self.assertEqual(data.get("session_id"), "demo")
        # evaluator status must be present and valid
        ev = data.get("evaluator", {})
        self.assertIn(ev.get("status"), {"passed", "failed"})
        # confidence should be numeric
        self.assertIsInstance(data.get("confidence", 0), (int, float))
        # if ranking present, ensure structure
        if "document_ranking" in data:
            self.assertIsInstance(data["document_ranking"], list)
            for item in data["document_ranking"]:
                self.assertIsInstance(item, dict)
                for rk in ("source", "score", "excerpt"):
                    self.assertIn(rk, item)


if __name__ == "__main__":
    unittest.main()
