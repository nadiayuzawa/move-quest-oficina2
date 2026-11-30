import os
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend_test_case import BackendTestCase


class CorsTest(BackendTestCase):
    allowed_origin = "http://127.0.0.1:51264"
    other_origin = "http://127.0.0.1:51265"

    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, {"CORS_ALLOWED_ORIGINS": cls.allowed_origin}):
            super().setUpClass()

    def setUp(self):
        self.client = self.enterContext(TestClient(self.backend.app))

    def test_allows_html5_origin(self):
        response = self.client.get("/auth/start", headers={"Origin": self.allowed_origin})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("access-control-allow-origin"), self.allowed_origin)
        self.assertIn("login_url", response.json())

        preflight = self.client.options("/progress/complete", headers={
            "Origin": self.allowed_origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        })
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight.headers.get("access-control-allow-origin"), self.allowed_origin)
        self.assertIn("authorization", preflight.headers["access-control-allow-headers"].lower())

    def test_does_not_allow_other_origin(self):
        response = self.client.get("/auth/start", headers={"Origin": self.other_origin})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("access-control-allow-origin", response.headers)

        preflight = self.client.options("/progress/complete", headers={
            "Origin": self.other_origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        })
        self.assertEqual(preflight.status_code, 400)
        self.assertNotIn("access-control-allow-origin", preflight.headers)
