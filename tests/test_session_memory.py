import tempfile
import unittest
from pathlib import Path

from memory.session_store import SessionStore


class SessionStoreMemoryOptimizationTest(unittest.TestCase):
    def test_compacts_old_turns_into_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "session_memory.db"
            store = SessionStore(db_path=db_path, max_messages=3)

            for i in range(6):
                store.append("session-1", "user", f"question {i}")
                store.append("session-1", "assistant", f"answer {i}")

            history = store.get("session-1")
            roles = [item["role"] for item in history]
            self.assertIn("system", roles)
            self.assertLessEqual(len([item for item in history if item["role"] in {"user", "assistant"}]), 3)


if __name__ == "__main__":
    unittest.main()
