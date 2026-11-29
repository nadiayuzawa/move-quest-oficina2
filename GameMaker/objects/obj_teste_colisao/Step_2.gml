// O End Step roda depois que o GameMaker despacha as colisões deste quadro.
var _caso = casos[caso_atual];
var _passou = jogo.resultado == _caso.resultado && jogo.mensagem == _caso.mensagem;

if (_caso.resultado == "vitoria")
{
    var _proxima = min(_caso.fase + 1, array_length(global.salas_fases));
    _passou = _passou && !jogo.playing && !instance_exists(alvo)
        && array_length(global.progresso_concluidas) == 1
        && progresso_fase_concluida(_caso.fase) && global.progresso_ultima_fase == _proxima;
}
else
{
    _passou = _passou && instance_exists(alvo)
        && array_length(global.progresso_concluidas) == 0 && global.progresso_ultima_fase == 1;
    if (_caso.resultado == "derrota")
    {
        _passou = _passou && !jogo.playing && !jogador.moving && jogador.sprite_index == spr_playerDead;
    }
    else
    {
        _passou = _passou && jogo.playing;
    }
}

_passou = _passou && !instance_exists(obj_progresso);
show_debug_message("[Colisao] " + (_passou ? "OK" : "FALHOU") + " - " + _caso.nome);
if (!_passou) falhas++;

instance_destroy(jogador);
instance_destroy(jogo);
if (instance_exists(alvo)) instance_destroy(alvo);

caso_atual++;
if (caso_atual == array_length(casos))
{
    show_debug_message("[Colisao] " + string(falhas) + " falha(s)");
    game_end();
    exit;
}

preparar_caso();
