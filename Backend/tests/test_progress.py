import os
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest.mock import patch


class NextLastLevelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app_path = Path(__file__).resolve().parents[1] / "app" / "main.py"
        spec = spec_from_file_location("_move_quest_progress_test_app", app_path)
        cls.backend = module_from_spec(spec)

        # main.py lê a configuração e cria os clientes durante a importação.
        test_env = {
            "SUPABASE_URL": "https://supabase.invalid",
            "SUPABASE_KEY": "test-public-key",
            "SUPABASE_SERVICE_ROLE_KEY": "test-service-role-key",
            "BACKEND_URL": "http://127.0.0.1:8000",
            "TOTAL_LEVELS": "3",
        }
        with (
            patch.dict(os.environ, test_env),
            patch("dotenv.load_dotenv", return_value=False),
            patch("supabase.create_client"),
        ):
            spec.loader.exec_module(cls.backend)

    def test_completing_first_level_unlocks_second_level(self):
        self.assertEqual(self.backend.next_last_level(1, 1), 2)

    def test_replaying_first_level_does_not_lose_third_level(self):
        self.assertEqual(self.backend.next_last_level(3, 1), 3)

    def test_completing_final_level_does_not_exceed_total(self):
        self.assertEqual(self.backend.next_last_level(3, 3), 3)
