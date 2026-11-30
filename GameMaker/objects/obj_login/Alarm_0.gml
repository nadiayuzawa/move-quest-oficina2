
if (login_state == LoginState.WAITING_BROWSER &&
    flow_id != "") {

    var headers = ds_map_create();
    headers[? "Authorization"] = "Bearer " + login_token;
    request_status = http_request(global.backend_url + "/auth/status/" + flow_id, "GET", headers, "");
    ds_map_destroy(headers);
    if (request_status < 0) {
        remover_link_login_web();
        login_state = LoginState.ERROR;
        login_message = "Erro ao consultar login.";
    }
}
