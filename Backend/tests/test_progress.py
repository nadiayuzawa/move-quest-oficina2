import os
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import ANY, Mock, patch

from fastapi.testclient import TestClient


class ProgressTestCase(unittest.TestCase):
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


class NextLastLevelTest(ProgressTestCase):
    def test_completing_first_level_unlocks_second_level(self):
        self.assertEqual(self.backend.next_last_level(1, 1), 2)

    def test_replaying_first_level_does_not_lose_third_level(self):
        self.assertEqual(self.backend.next_last_level(3, 1), 3)

    def test_completing_final_level_does_not_exceed_total(self):
        self.assertEqual(self.backend.next_last_level(3, 3), 3)


class ProgressRoutesTest(ProgressTestCase):
    player_id = "00000000-0000-4000-8000-000000000001"

    def setUp(self):
        self.client = self.enterContext(TestClient(self.backend.app))
        self.players = Mock()
        self.player_progress = Mock()
        self.level_progress = Mock()
        self.database = self.enterContext(patch.object(self.backend, "admin_client"))
        self.database.table.side_effect = {
            "players": self.players,
            "player_progress": self.player_progress,
            "level_progress": self.level_progress,
        }.__getitem__
        self.player_lookup = self.players.select.return_value.eq.return_value.limit.return_value
        self.player_lookup.execute.return_value = SimpleNamespace(data=[{"id": self.player_id}])
        self.last_level_lookup = (
            self.player_progress.select.return_value.eq.return_value.limit.return_value
        )
        self.completed_lookup = self.level_progress.select.return_value.eq.return_value.eq.return_value
        self.last_level_lookup.execute.return_value = SimpleNamespace(data=[])
        self.completed_lookup.execute.return_value = SimpleNamespace(data=[])

    def assert_progress(self, response, last_level, completed_levels, all_completed=False):
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "player_id": self.player_id,
            "last_level": last_level,
            "completed_levels": completed_levels,
            "total_levels": 3,
            "all_completed": all_completed,
        })

    def test_get_progress_defaults_to_first_level(self):
        response = self.client.get(f"/progress/{self.player_id}")

        self.assert_progress(response, 1, [])

    def test_get_progress_returns_saved_level_and_sorted_completions(self):
        self.last_level_lookup.execute.return_value = SimpleNamespace(data=[{"last_level": 3}])
        self.completed_lookup.execute.return_value = SimpleNamespace(
            data=[{"level": 3}, {"level": 1}, {"level": 2}]
        )

        response = self.client.get(f"/progress/{self.player_id}")

        self.assert_progress(response, 3, [1, 2, 3], all_completed=True)

    def test_complete_records_first_level_and_unlocks_second(self):
        self.last_level_lookup.execute.side_effect = [
            SimpleNamespace(data=[]),
            SimpleNamespace(data=[{"last_level": 2}]),
        ]
        self.completed_lookup.execute.return_value = SimpleNamespace(data=[{"level": 1}])

        response = self.client.post(
            "/progress/complete", json={"player_id": self.player_id, "level": 1}
        )

        self.assert_progress(response, 2, [1])
        self.level_progress.upsert.assert_called_once_with(
            {"player_id": self.player_id, "level": 1, "completed": True, "completed_at": ANY},
            on_conflict="player_id,level",
            ignore_duplicates=True,
        )
        self.level_progress.upsert.return_value.execute.assert_called_once_with()
        self.player_progress.upsert.assert_called_once_with(
            {"player_id": self.player_id, "last_level": 2, "updated_at": ANY},
            on_conflict="player_id",
        )
        self.player_progress.upsert.return_value.execute.assert_called_once_with()

    def test_complete_rejects_level_above_total_without_querying_database(self):
        response = self.client.post(
            "/progress/complete", json={"player_id": self.player_id, "level": 4}
        )

        self.assertEqual(response.status_code, 400)
        self.database.table.assert_not_called()

    def test_complete_rejects_level_zero_without_querying_database(self):
        response = self.client.post(
            "/progress/complete", json={"player_id": self.player_id, "level": 0}
        )

        self.assertEqual(response.status_code, 422)
        self.database.table.assert_not_called()

    def test_reset_only_deletes_completions_for_the_requested_player(self):
        self.last_level_lookup.execute.return_value = SimpleNamespace(data=[{"last_level": 1}])

        response = self.client.post(f"/progress/reset/{self.player_id}")

        self.assert_progress(response, 1, [])
        self.level_progress.delete.assert_called_once_with()
        delete_filter = self.level_progress.delete.return_value.eq
        delete_filter.assert_called_once_with("player_id", self.player_id)
        delete_filter.return_value.execute.assert_called_once_with()
        self.player_progress.upsert.assert_called_once_with(
            {"player_id": self.player_id, "last_level": 1, "updated_at": ANY},
            on_conflict="player_id",
        )
        self.player_progress.upsert.return_value.execute.assert_called_once_with()

    def test_routes_return_not_found_for_unknown_player(self):
        self.player_lookup.execute.return_value = SimpleNamespace(data=[])
        requests = (
            ("GET", f"/progress/{self.player_id}", {}),
            ("POST", "/progress/complete", {"json": {"player_id": self.player_id, "level": 1}}),
            ("POST", f"/progress/reset/{self.player_id}", {}),
        )
        for method, path, kwargs in requests:
            with self.subTest(method=method, path=path):
                self.database.table.reset_mock()

                response = self.client.request(method, path, **kwargs)

                self.assertEqual(response.status_code, 404)
                self.database.table.assert_called_once_with("players")
                self.player_progress.upsert.assert_not_called()
                self.level_progress.upsert.assert_not_called()
                self.level_progress.delete.assert_not_called()

    def test_get_progress_rejects_invalid_uuid_without_querying_database(self):
        response = self.client.get("/progress/invalid-uuid")

        self.assertEqual(response.status_code, 422)
        self.database.table.assert_not_called()
