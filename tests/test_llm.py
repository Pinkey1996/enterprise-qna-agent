import unittest

from config.settings import LLM_MODEL


class LlmConfigurationTests(unittest.TestCase):
    def test_model_name_is_configured(self):
        self.assertTrue(LLM_MODEL)


if __name__ == "__main__":
    unittest.main()
