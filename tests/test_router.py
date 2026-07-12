import unittest

from graph.router import route


class RouterTests(unittest.TestCase):
    def test_latest_request_uses_web_route(self):
        self.assertIn("web", route({"question": "Latest beer market trends"}))


if __name__ == "__main__":
    unittest.main()
