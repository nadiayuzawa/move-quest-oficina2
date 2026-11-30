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
        self.session_token = response.json()["session_token"]
        self.headers = {"Authorization": f"Bearer {self.session_token}"}
        self.digest = self.backend.credential_digest(self.session_token)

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
        response = self.client.get(f"/auth/status/{self.flow_id}", headers=self.headers)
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
        self.assertNotIn(self.digest, self.backend.active_sessions)
        self.assert_flow_status("error", None)

    def test_logout_ends_session_and_rejects_second_attempt(self):
        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)
        payload = {"flow_id": self.flow_id}

        response = self.client.post("/auth/logout", json=payload, headers=self.headers)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
        self.assert_flow_status("logged_out", None)
        self.assertEqual(self.client.post("/auth/logout", json=payload, headers=self.headers).status_code, 401)
        self.auth_client.auth.admin.sign_out.assert_called_once_with(self.access_token, "local")

    def test_expired_flow_returns_gone_and_is_removed(self):
        self.backend.login_flows[self.flow_id]["expires_at"] = datetime(
            2000, 1, 1, tzinfo=timezone.utc
        )

        response = self.client.get(f"/auth/status/{self.flow_id}", headers=self.headers)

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

        response = self.client.post("/auth/logout", json={"flow_id": self.flow_id}, headers=self.headers)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Não foi possível encerrar a sessão."})
        sign_out.assert_called_once_with(self.access_token, "local")
        self.assertEqual(self.backend.active_sessions[self.digest]["access_token"], self.access_token)
        self.assert_flow_status("success", self.player)

    def test_progress_is_scoped_to_the_authenticated_player(self):
        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)

        second = self.client.get("/auth/start").json()
        second_id = "00000000-0000-4000-8000-000000000002"
        second_headers = {"Authorization": f"Bearer {second['session_token']}"}
        second_user = self.auth_client.auth.get_user.return_value.user
        second_user.id = second_id
        second_user.identities = [
            SimpleNamespace(provider="google", identity_data={"sub": "other-test-user"})
        ]
        self.assertEqual(
            self.client.post("/auth/complete", json={
                "flow_id": second["flow_id"], "access_token": "other-test-token",
            }).status_code,
            200,
        )

        path = f"/progress/{second_id}"
        table = self.admin_client.table
        table.reset_mock()
        for method, route, kwargs in (
            ("GET", path, {}),
            ("POST", "/progress/complete", {"json": {"player_id": second_id, "level": 1}}),
            ("POST", f"/progress/reset/{second_id}", {}),
        ):
            with self.subTest(route=route):
                response = self.client.request(method, route, headers=self.headers, **kwargs)
                self.assertEqual(response.status_code, 403)
        table.assert_not_called()

        players = SimpleNamespace(data=[{"id": second_id}])
        lookup = table.return_value.select.return_value.eq.return_value
        lookup.limit.return_value.execute.side_effect = [players, SimpleNamespace(data=[])]
        lookup.eq.return_value.execute.return_value = SimpleNamespace(data=[])
        response = self.client.get(path, headers=second_headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["player_id"], second_id)

    def test_progress_rejects_missing_invalid_pending_expired_and_revoked_sessions(self):
        path = f"/progress/{self.player['id']}"
        for headers in ({}, {"Authorization": "Bearer invalid-token"}, self.headers):
            with self.subTest(kind=len(headers)):
                response = self.client.get(path, headers=headers)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.admin_client.table.assert_not_called()

        self.simulate_google_user()
        self.assertEqual(self.complete_login().status_code, 200)
        self.assertEqual(
            self.client.post("/auth/logout", json={"flow_id": self.flow_id}, headers=self.headers).status_code,
            200,
        )
        self.admin_client.table.reset_mock()
        self.assertEqual(self.client.get(path, headers=self.headers).status_code, 401)

        expired_flow = self.client.get("/auth/start").json()
        expired_token = expired_flow["session_token"]
        expired_headers = {"Authorization": f"Bearer {expired_token}"}
        self.assertEqual(
            self.client.post("/auth/complete", json={
                "flow_id": expired_flow["flow_id"], "access_token": self.access_token,
            }).status_code,
            200,
        )
        expired_digest = self.backend.credential_digest(expired_token)
        self.backend.active_sessions[expired_digest]["expires_at"] = datetime(2000, 1, 1, tzinfo=timezone.utc)
        self.admin_client.table.reset_mock()
        self.assertEqual(self.client.get(path, headers=expired_headers).status_code, 401)
        self.assertNotIn(expired_digest, self.backend.active_sessions)
        self.admin_client.table.assert_not_called()

    def test_login_status_requires_the_matching_game_credential(self):
        other = self.client.get("/auth/start").json()
        status_path = f"/auth/status/{self.flow_id}"
        self.assertEqual(self.client.get(status_path).status_code, 401)
        self.assertEqual(self.client.get(status_path, headers={
            "Authorization": f"Bearer {other['session_token']}",
        }).status_code, 401)
        self.assert_flow_status("pending", None)
