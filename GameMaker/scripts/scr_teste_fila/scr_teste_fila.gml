function teste_fila_registrar(_descricao, _passou)
{
    show_debug_message("[Fila] " + (_passou ? "OK" : "FALHOU") + " - " + _descricao);
    return _passou ? 0 : 1;
}

function testar_fila_comandos()
{
    var _falhas = 0;
    _falhas += teste_fila_registrar("Sem obj_game, a fila nao e editavel", !sequencia_editavel());

    var _jogo = instance_create_depth(0, 0, 0, obj_game);
    var _up = adicionar_comando("up");
    var _right = adicionar_comando("right");
    var _down = adicionar_comando("down");
    _falhas += teste_fila_registrar("Adiciona comandos em ordem",
        _up && _right && _down && json_stringify(_jogo.commands) == json_stringify(["up", "right", "down"]));

    var _removeu = remover_comando(1);
    _falhas += teste_fila_registrar("Remove o comando do meio preservando a ordem",
        _removeu && json_stringify(_jogo.commands) == json_stringify(["up", "down"]));

    var _negativo = remover_comando(-1);
    var _fora = remover_comando(array_length(_jogo.commands));
    _falhas += teste_fila_registrar("Recusa indices invalidos sem alterar a fila",
        !_negativo && !_fora && json_stringify(_jogo.commands) == json_stringify(["up", "down"]));

    var _limpou = limpar_comandos();
    _falhas += teste_fila_registrar("Limpa a fila editavel", _limpou && array_length(_jogo.commands) == 0);

    var _aceitos = 0;
    for (var _i = 0; _i < _jogo.max_commands; _i++)
    {
        if (adicionar_comando("left")) _aceitos++;
    }
    var _excedeu = adicionar_comando("right");
    _falhas += teste_fila_registrar("Aceita exatamente o limite de comandos",
        _aceitos == _jogo.max_commands && !_excedeu
        && json_stringify(_jogo.commands) == json_stringify(array_create(_jogo.max_commands, "left")));

    // Use uma fila abaixo do limite para que um bloqueio de inclusao dependa do estado.
    _jogo.commands = ["up", "down"];
    _jogo.playing = true;
    var _adicionou = adicionar_comando("right");
    _removeu = remover_comando(0);
    _limpou = limpar_comandos();
    _falhas += teste_fila_registrar("Bloqueia edicao durante a execucao",
        !_adicionou && !_removeu && !_limpou
        && json_stringify(_jogo.commands) == json_stringify(["up", "down"]));

    _jogo.playing = false;
    _jogo.resultado = "vitoria";
    _adicionou = adicionar_comando("right");
    _removeu = remover_comando(0);
    _limpou = limpar_comandos();
    _falhas += teste_fila_registrar("Bloqueia edicao apos o fim da fase",
        !_adicionou && !_removeu && !_limpou
        && json_stringify(_jogo.commands) == json_stringify(["up", "down"]));

    instance_destroy(_jogo);
    show_debug_message("[Fila] " + string(_falhas) + " falha(s)");
}
