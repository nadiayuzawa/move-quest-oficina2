
enum LoginState {
    IDLE,
    WAITING_BROWSER,
    AUTHENTICATED,
    ERROR
}

login_state = LoginState.IDLE;
link_login_web = -1;

remover_link_login_web = function()
{
    if (link_login_web != -1 && clickable_exists(link_login_web))
    {
        clickable_delete(link_login_web);
    }
    link_login_web = -1;
};

flow_id = "";
login_token = "";
if (!variable_global_exists("session_token")) global.session_token = "";
player_name = "";

request_start = -1;
request_status = -1;

login_message = "Entre com sua conta Google";


// Variáveis compartilhadas com obj_menu
if (!variable_global_exists("logged_in")) {
    global.logged_in = false;
}

if (!variable_global_exists("player_name")) {
    global.player_name = "";
}

if (!variable_global_exists("player_id")) {
    global.player_id = "";
}


// Controle de conclusão de todas as fases
if (!variable_global_exists("todas_fases_concluidas")) {
    global.todas_fases_concluidas = false;
}
