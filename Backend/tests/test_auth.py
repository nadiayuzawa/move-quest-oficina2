from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend_test_case import BackendTestCase


class AuthRoutesTest(BackendTestCase):
    access_token = "test-access-token"
    player = {
        "id": "00000000-0000-4000-8000-000000000001",
        "google_id": "test-google-user",
        "email": "player@example.invalid",
        "display_name": "Jogador de teste",
    }

    def setUp(self):
        self.auth_client = self.enterContext(patch.object(self.backend, "auth_client"))
        self.admin_client = self.enterContext(patch.object(self.backend, "admin_client"))
        self.enterContext(patch.object(self.backend, "login_flows", {}))
        self.enterContext(patch.object(self.backend, "active_sessions", {}))
        self.client = self.enterContext(TestClient(self.backend.app))

        response = self.client.get("/auth/start")
        self.assertEqual(response.status_code, 200)
        self.flow_id = response.json()["flow_id"]

    def complete_login(self):
        return self.client.post(
            "/auth/complete",
            json={"flow_id": self.flow_id, "access_token": self.access_token},
        )

    def simulate_google_user(self):
        identity = SimpleNamespace(
            provider="google",
            identity_data={"sub": self.player["google_id"]},
        )
        user = SimpleNamespace(
            id=self.player["id"],
            email=self.player["email"],
            user_metadata={"full_name": self.player["display_name"]},
            identities=[identity],
        )
        self.auth_client.auth.get_user.return_value = SimpleNamespace(user=user)

    def assert_flow_status(self, status, player):
        response = self.client.get(f"/auth/status/{self.flow_id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": status, "player": player})

    def test_accepts_google_login_and_upserts_player(self):
        self.simulate_google_user()

        response = self.complete_login()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
        self.auth_client.auth.get_user.assert_called_once_with(self.access_token)
        self.admin_client.table.assert_called_once_with("players")
        upsert = self.admin_client.table.return_value.upsert
        upsert.assert_called_once_with(self.player, on_conflict="id")
        upsert.return_value.execute.assert_called_once_with()
        self.assert_flow_status("success", self.player)

    def test_rejects_token_without_user_and_does_not_create_session(self):
        self.auth_client.auth.get_user.return_value = SimpleNamespace(user=None)

        response = self.complete_login()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Usuário inválido.")
        self.auth_client.auth.get_user.assert_called_once_with(self.access_token)
        self.admin_client.table.assert_not_called()
        self.assertNotIn(self.flow_id, self.backend.active_sessions)
        self.assert_flow_status("error", None)

    def test_logout_ends_session_and_rejects_second_attempt(self):
        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)
        payload = {"flow_id": self.flow_id}

        response = self.client.post("/auth/logout", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
        self.assert_flow_status("logged_out", None)
        self.assertEqual(self.client.post("/auth/logout", json=payload).status_code, 401)
        self.auth_client.auth.admin.sign_out.assert_called_once_with(self.access_token, "local")

    def test_expired_flow_returns_gone_and_is_removed(self):
        self.backend.login_flows[self.flow_id]["expires_at"] = datetime(
            2000, 1, 1, tzinfo=timezone.utc
        )

        response = self.client.get(f"/auth/status/{self.flow_id}")

        self.assertEqual(response.status_code, 410)
        self.assertEqual(response.json(), {"detail": "Login expirado."})
        self.assertNotIn(self.flow_id, self.backend.login_flows)

    def test_completed_flow_cannot_be_reused(self):
        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)

        response = self.complete_login()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "Este fluxo de login já foi utilizado."})
        self.auth_client.auth.get_user.assert_called_once_with(self.access_token)
        self.admin_client.table.return_value.upsert.assert_called_once()
        self.assert_flow_status("success", self.player)

    def test_logout_failure_preserves_authenticated_session(self):
        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)
        sign_out = self.auth_client.auth.admin.sign_out
        sign_out.side_effect = RuntimeError("Falha simulada no logout")

        response = self.client.post("/auth/logout", json={"flow_id": self.flow_id})

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Não foi possível encerrar a sessão."})
        sign_out.assert_called_once_with(self.access_token, "local")
        self.assertEqual(self.backend.active_sessions[self.flow_id], self.access_token)
        self.assert_flow_status("success", self.player)
