import unittest
from fastapi.testclient import TestClient
from app import app


class ChatEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_chat_accepts_messages_and_returns_answer(self) -> None:
        payload = {
            "messages": [
                {"role": "system", "content": "You are an assistant."},
                {"role": "user", "content": "Show top 5 products by revenue"}
            ]
        }
        response = self.client.post("/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("answer", data)
        self.assertIn("evaluator", data)
        self.assertIn(data["evaluator"]["status"], {"passed", "failed"})

    def test_chat_rejects_when_no_user_message(self) -> None:
        payload = {
            "messages": [
                {"role": "system", "content": "You are an assistant."},
                {"role": "assistant", "content": "I can help."}
            ]
        }
        response = self.client.post("/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
