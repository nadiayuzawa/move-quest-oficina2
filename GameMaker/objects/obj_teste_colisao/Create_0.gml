global.player_id = "";
falhas = 0;
caso_atual = 0;
casos = [
    {nome: "Sem contato", fase: 1, alvo: obj_obstaculo, sprite: spr_paredeY, distancia: 3,
        resultado: "", mensagem: ""},
    {nome: "Parede", fase: 1, alvo: obj_obstaculo, sprite: spr_paredeY, distancia: 0,
        resultado: "derrota", mensagem: "Você bateu na parede!"},
    {nome: "Fantasma", fase: 1, alvo: obj_obstaculo, sprite: spr_ghost, distancia: 0,
        resultado: "derrota", mensagem: "Você encostou em um fantasma!"},
    {nome: "Objetivo de fase intermediária", fase: 2, alvo: obj_objetivo, sprite: spr_chegada, distancia: 0,
        resultado: "vitoria", mensagem: "Você chegou ao objetivo!"},
    {nome: "Objetivo da última fase", fase: array_length(global.salas_fases), alvo: obj_objetivo,
        sprite: spr_chegada, distancia: 0, resultado: "vitoria", mensagem: "Você completou todas as fases!"}
];

preparar_caso = function()
{
    var _caso = casos[caso_atual];
    global.fase = _caso.fase;
    progresso_resetar();

    jogo = instance_create_depth(0, 0, 0, obj_game);
    jogador = instance_create_depth(celula_x(2), celula_y(2), 0, obj_player);
    alvo = instance_create_depth(celula_x(2 + _caso.distancia), celula_y(2), 0, _caso.alvo);
    alvo.sprite_index = _caso.sprite;
    if (_caso.alvo == obj_obstaculo) alvo.mask_index = spr_ghost;

    jogo.commands = ["right"];
    jogo.playing = true;
};

preparar_caso();
