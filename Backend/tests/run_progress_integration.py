"""Run the GameMaker progress integration checks against an HTTP stub."""

import argparse
import json
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread


PLAYER_ID = "00000000-0000-4000-8000-000000000052"
LOAD_PATH = f"/progress/{PLAYER_ID}"
SAVE_PATH = "/progress/complete"
SAVE_BODY = {"player_id": PLAYER_ID, "level": 2}
AUTHORIZATION = "Bearer test-progress-session"


class ProgressAPI(HTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), ProgressHandler)
        self.requests = []


class ProgressHandler(BaseHTTPRequestHandler):
    def send_progress(self, last_level, completed_levels):
        body = json.dumps({
            "player_id": PLAYER_ID,
            "last_level": last_level,
            "completed_levels": completed_levels,
            "total_levels": 3,
            "all_completed": len(completed_levels) == 3,
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Authorization") != AUTHORIZATION:
            self.send_error(401)
            return
        self.server.requests.append(("GET", self.path, None))
        if self.path == LOAD_PATH:
            if ("POST", SAVE_PATH, SAVE_BODY) in self.server.requests:
                self.send_progress(3, [1, 2, 3])
            else:
                self.send_progress(2, [1])
        else:
            self.send_error(404)

    def do_POST(self):
        if self.headers.get("Authorization") != AUTHORIZATION:
            self.send_error(401)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            self.server.requests.append(("POST", self.path, None))
            self.send_error(400)
            return

        self.server.requests.append(("POST", self.path, body))
        if self.path != SAVE_PATH:
            self.send_error(404)
        elif self.headers.get_content_type() != "application/json" or body != SAVE_BODY:
            self.send_error(400)
        else:
            self.send_progress(3, [1, 2])

    def log_message(self, format, *args):
        pass


def run_integration(runner, game):
    with tempfile.TemporaryDirectory(prefix="movequest-progress-") as temp:
        output = Path(temp) / "runner.log"
        with ProgressAPI() as api:
            worker = Thread(target=api.serve_forever)
            worker.start()
            try:
                result = subprocess.run(
                    [
                        str(runner), "-game", str(game),
                        "--testar-progresso", str(api.server_port),
                        "-output", str(output), "-jsonErrors",
                    ],
                    cwd=game.parent,
                    timeout=20,
                    capture_output=True,
                )
            finally:
                api.shutdown()
                worker.join()

        lines = output.read_text(encoding="utf-8", errors="replace").splitlines() if output.exists() else []
        for line in lines:
            if line.startswith("[Progresso]") or line == "Fase 2 salva no backend.":
                print(line)

        expected_requests = [
            ("GET", LOAD_PATH, None), ("POST", SAVE_PATH, SAVE_BODY), ("GET", LOAD_PATH, None)
        ]
        if result.returncode != 0:
            error = result.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Runner encerrou com código {result.returncode}: {error}")
        if api.requests != expected_requests:
            raise RuntimeError(f"Requisições HTTP inesperadas: {api.requests!r}")

        expected_log = [
            "[Progresso] OK - Carregar",
            "Fase 2 salva no backend.",
            "[Progresso] OK - Salvar",
            "[Progresso] OK - Retomar após concluir todas as fases",
        ]
        progress_log = [line for line in lines if line.startswith("[Progresso]") or line in expected_log]
        if progress_log != expected_log:
            raise RuntimeError(f"Resultado inesperado do Runner (código {result.returncode}).")

    print("Integração GameMaker–API: 3 testes passaram.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", required=True, type=Path)
    parser.add_argument("--game", required=True, type=Path)
    args = parser.parse_args()
    try:
        run_integration(args.runner.resolve(strict=True), args.game.resolve(strict=True))
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Falha na integração: {error}\n")


if __name__ == "__main__":
    main()
