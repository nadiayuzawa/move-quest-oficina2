if (get_timer() >= prazo)
{
    show_debug_message("[Progresso] FALHOU - Tempo limite na etapa " + string(etapa));
    game_end();
    exit;
}

if (etapa == 0 && global.progresso_carregado)
{
    var _carregou = progresso_fase_inicial() == 2
        && array_length(global.progresso_concluidas) == 1 && progresso_fase_concluida(1);
    show_debug_message("[Progresso] " + (_carregou ? "OK" : "FALHOU") + " - Carregar");
    if (!_carregou)
    {
        game_end();
        exit;
    }

    etapa = 1;
    prazo = get_timer() + 5000000;
    progresso_salvar_fase(2);
    exit;
}

if (etapa == 1 && ds_map_empty(obj_progresso.req_salvar))
{
    // O executor também exige a mensagem de sucesso HTTP emitida por obj_progresso.
    var _atualizou = progresso_fase_inicial() == 3
        && array_length(global.progresso_concluidas) == 2 && progresso_fase_concluida(2);
    show_debug_message("[Progresso] " + (_atualizou ? "OK" : "FALHOU") + " - Salvar");
    if (!_atualizou)
    {
        game_end();
        exit;
    }

    etapa = 2;
    prazo = get_timer() + 5000000;
    progresso_resetar();
    progresso_carregar();
    exit;
}

if (etapa == 2 && global.progresso_carregado)
{
    var _retomou = progresso_fase_inicial() == 3
        && array_length(global.progresso_concluidas) == 3
        && progresso_fase_concluida(1) && progresso_fase_concluida(2) && progresso_fase_concluida(3);
    show_debug_message("[Progresso] " + (_retomou ? "OK" : "FALHOU") + " - Retomar após concluir todas as fases");
    game_end();
}
