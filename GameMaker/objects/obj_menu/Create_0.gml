for (var _i = 1; _i <= parameter_count(); _i++)
{
    if (parameter_string(_i) == "--testar-fila")
    {
        testar_fila_comandos();
        game_end();
        exit;
    }
    if (parameter_string(_i) == "--testar-movimento")
    {
        testar_movimento();
        game_end();
        exit;
    }
    if (parameter_string(_i) == "--testar-colisao")
    {
        room_goto(rm_teste_colisao);
        exit;
    }
    if (parameter_string(_i) == "--testar-progresso")
    {
        var _porta = _i < parameter_count() ? parameter_string(_i + 1) : "";
        if (string_length(_porta) == 0 || string_length(_porta) > 5 || string_digits(_porta) != _porta)
        {
            show_debug_message("[Progresso] FALHOU - Porta local inválida");
            game_end();
            exit;
        }
        global.porta_teste_progresso = real(_porta);
        if (global.porta_teste_progresso < 1 || global.porta_teste_progresso > 65535)
        {
            show_debug_message("[Progresso] FALHOU - Porta local fora do intervalo");
            game_end();
            exit;
        }
        room_goto(rm_teste_progresso);
        exit;
    }
}

// Botão NOVO JOGO
btn_novo_w = 260;
btn_novo_h = 70;
btn_novo_x = room_width / 2 - btn_novo_w - 10;
btn_novo_y = room_height / 2 + 80;
novo_hover = false;

// Botão CONTINUAR
btn_cont_w = 260;
btn_cont_h = 70;
btn_cont_x = room_width / 2 + 10;
btn_cont_y = btn_novo_y;
cont_hover = false;

// Botão SAIR
logout_w = 540;
logout_h = 70;
logout_x = room_width / 2 - logout_w / 2;
logout_y = btn_novo_y + btn_novo_h + 20;

logout_hover = false;

novo_pendente = false;
continuar_pendente = false;

// Estado inicial do login
if (!variable_global_exists("logged_in")) {
    global.logged_in = false;
    global.player_name = "";
    global.player_id = "";
}

// Configuração do logout
backend_url = "http://127.0.0.1:8000";

logout_pending = false;
logout_request = -1;
logout_hover = false;

novo_pendente = false;
continuar_pendente = false;
