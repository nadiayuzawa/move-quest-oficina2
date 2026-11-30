
var request_id = async_load[? "id"];
var status_code = async_load[? "http_status"];


// =====================================
// 1. RESPOSTA DO INÍCIO DO LOGIN
// =====================================


if (request_id == request_start) {

    if (status_code >= 200 && status_code < 300) {

        var response = json_parse(
            async_load[? "result"]
        );

        flow_id = response.flow_id;
        login_token = response.session_token;

        if (os_browser != browser_not_a_browser)
        {
            remover_link_login_web();
            link_login_web = clickable_add_ext(
                16, 16, sprite_get_tpe(spr_play, 0), response.login_url, "_blank", "", 1, 2
            );
        }
        else
        {
            url_open(response.login_url);
        }

        // Agenda consulta de status
        alarm[0] = 30;

    } else {

        login_state = LoginState.ERROR;
        login_message = "Erro ao iniciar login.";

        show_debug_message(
            "Erro ao iniciar login: " +
            string(status_code)
        );
    }
}

// =====================================
// 2. RESPOSTA DA CONSULTA DE STATUS
// =====================================

if (request_id == request_status) {

    if (status_code >= 200 && status_code < 300) {
		
		var result = async_load[? "result"];

		show_debug_message("HTTP STATUS: " + string(status_code));

        var response = json_parse(
            async_load[? "result"]
        );

        if (response.status == "success") {
            remover_link_login_web();

            // Login concluído
            login_state = LoginState.AUTHENTICATED;

            player_name = response.player.display_name;

            // Compartilha os dados com o objeto menu
            global.logged_in = true;
            global.player_name = response.player.display_name;
            global.player_id = response.player.id;
			
			global.flow_id = flow_id;
            global.session_token = login_token;
            login_token = "";

            login_message = "Login realizado com sucesso!";

            // T41 - Busca a última fase e as fases concluídas do jogador
            progresso_resetar();
            progresso_carregar();

            show_debug_message(
                "Jogador autenticado: " + player_name
            );

        }
        else if (response.status == "pending") {

            // Continua aguardando autenticação
            alarm[0] = 30;

        }
        else {

            login_state = LoginState.ERROR;
            login_message = "Falha na autenticacao.";
            remover_link_login_web();

        }

    } else {

        login_state = LoginState.ERROR;
        login_message = "Erro ao consultar login.";
        remover_link_login_web();

        show_debug_message(
            "Erro ao consultar status: " +
            string(status_code)
        );
    }
}
