import os
import unittest

from fastapi.testclient import TestClient

from app import app


class ApiAuthAndValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.original_api_key = os.getenv("API_KEY")
        os.environ.pop("API_KEY", None)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        if self.original_api_key is None:
            os.environ.pop("API_KEY", None)
        else:
            os.environ["API_KEY"] = self.original_api_key

    def test_health_endpoint_is_public(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_ask_accepts_valid_question_without_auth_when_not_configured(self) -> None:
        response = self.client.post("/chat", json={"question": "Show top 5 products by revenue"})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("answer", payload)
        self.assertIn("session_id", payload)

    def test_ask_requires_api_key_when_configured(self) -> None:
        os.environ["API_KEY"] = "demo-key"
        client = TestClient(app)

        blocked = client.post("/chat", json={"question": "Show top 5 products by revenue"})
        self.assertEqual(blocked.status_code, 401)

        allowed = client.post(
            "/chat",
            json={"question": "Show top 5 products by revenue"},
            headers={"X-API-Key": "demo-key"},
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertIn("answer", allowed.json())

    def test_ask_rejects_empty_question(self) -> None:
        response = self.client.post("/chat", json={"question": ""})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
