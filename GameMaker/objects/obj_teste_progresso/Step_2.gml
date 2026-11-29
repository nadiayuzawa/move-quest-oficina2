if (get_timer() >= prazo)
{
    show_debug_message("[Progresso] FALHOU - Tempo limite ao " + (salvando ? "salvar" : "carregar"));
    game_end();
    exit;
}

if (!salvando && global.progresso_carregado)
{
    var _carregou = progresso_fase_inicial() == 2
        && array_length(global.progresso_concluidas) == 1 && progresso_fase_concluida(1);
    show_debug_message("[Progresso] " + (_carregou ? "OK" : "FALHOU") + " - Carregar");
    if (!_carregou)
    {
        game_end();
        exit;
    }

    salvando = true;
    prazo = get_timer() + 5000000;
    progresso_salvar_fase(2);
    exit;
}

if (salvando && ds_map_empty(obj_progresso.req_salvar))
{
    // O executor também exige a mensagem de sucesso HTTP emitida por obj_progresso.
    var _atualizou = progresso_fase_inicial() == 3
        && array_length(global.progresso_concluidas) == 2 && progresso_fase_concluida(2);
    show_debug_message("[Progresso] " + (_atualizou ? "OK" : "FALHOU") + " - Salvar");
    game_end();
}
