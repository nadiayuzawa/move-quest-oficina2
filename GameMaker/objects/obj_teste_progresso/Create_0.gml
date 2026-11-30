global.backend_url = "http://127.0.0.1:" + string(global.porta_teste_progresso);
global.player_id = "00000000-0000-4000-8000-000000000052";
global.session_token = "test-progress-session";
progresso_resetar();

salvando = false;
prazo = get_timer() + 5000000;
progresso_carregar();
