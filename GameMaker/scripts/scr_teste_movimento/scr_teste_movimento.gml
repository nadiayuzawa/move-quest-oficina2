/// Avanca somente o Step do jogador, sem acionar os eventos da fase.
function teste_movimento_avancar(_jogo, _jogador, _indice)
{
    for (var _passo = 0; _passo < 120 && _jogo.playing && _jogo.command_index < _indice; _passo++)
    {
        with (_jogador) event_perform(ev_step, ev_step_normal);
    }
}

function teste_movimento_caso(_descricao, _coluna, _linha, _passos)
{
    var _jogo = instance_create_depth(0, 0, 0, obj_game);
    var _jogador = instance_create_depth(celula_x(_coluna), celula_y(_linha), 0, obj_player);
    for (var _i = 0; _i < array_length(_passos); _i++)
    {
        array_push(_jogo.commands, _passos[_i].comando);
    }
    _jogo.playing = true;

    var _passou = true;
    for (var _i = 0; _i < array_length(_passos); _i++)
    {
        var _esperado = _passos[_i];
        teste_movimento_avancar(_jogo, _jogador, _i + 1);

        var _estado_correto = _esperado.saiu
            ? (!_jogo.playing && _jogo.resultado == "derrota"
                && _jogo.mensagem == "O personagem saiu do tabuleiro!")
            : (_jogo.playing && _jogo.resultado == "");
        _passou = _passou && _estado_correto && !_jogador.moving
            && _jogo.command_index == _i + 1
            && _jogador.x == _esperado.x && _jogador.y == _esperado.y;
    }

    instance_destroy(_jogador);
    instance_destroy(_jogo);
    show_debug_message("[Movimento] " + (_passou ? "OK" : "FALHOU") + " - " + _descricao);
    return _passou ? 0 : 1;
}

function testar_movimento()
{
    var _falhas = 0;
    var _ultima_coluna = global.grade_cols - 1;
    var _ultima_linha = global.grade_lins - 1;
    var _meia_celula = global.celula / 2;

    _falhas += teste_movimento_caso("Direita", 2, 2,
        [{comando: "right", x: celula_x(3), y: celula_y(2), saiu: false}]);
    _falhas += teste_movimento_caso("Esquerda", 2, 2,
        [{comando: "left", x: celula_x(1), y: celula_y(2), saiu: false}]);
    _falhas += teste_movimento_caso("Cima", 2, 2,
        [{comando: "up", x: celula_x(2), y: celula_y(1), saiu: false}]);
    _falhas += teste_movimento_caso("Baixo", 2, 2,
        [{comando: "down", x: celula_x(2), y: celula_y(3), saiu: false}]);
    _falhas += teste_movimento_caso("Dois comandos em ordem", 2, 2, [
        {comando: "right", x: celula_x(3), y: celula_y(2), saiu: false},
        {comando: "up", x: celula_x(3), y: celula_y(1), saiu: false}
    ]);
    _falhas += teste_movimento_caso("Entra na ultima celula sem derrota", _ultima_coluna - 1, 2,
        [{comando: "right", x: celula_x(_ultima_coluna), y: celula_y(2), saiu: false}]);

    _falhas += teste_movimento_caso("Saida pela direita", _ultima_coluna, 2,
        [{comando: "right", x: celula_x(_ultima_coluna) + _meia_celula, y: celula_y(2), saiu: true}]);
    _falhas += teste_movimento_caso("Saida pela esquerda", 0, 2,
        [{comando: "left", x: celula_x(0) - _meia_celula, y: celula_y(2), saiu: true}]);
    _falhas += teste_movimento_caso("Saida pelo topo", 2, 0,
        [{comando: "up", x: celula_x(2), y: celula_y(0) - _meia_celula, saiu: true}]);
    _falhas += teste_movimento_caso("Saida pela base", 2, _ultima_linha,
        [{comando: "down", x: celula_x(2), y: celula_y(_ultima_linha) + _meia_celula, saiu: true}]);

    show_debug_message("[Movimento] " + string(_falhas) + " falha(s)");
}
