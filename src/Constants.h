#pragma once

// Todos os números de balanceamento ficam aqui: ajuste e recompile.
namespace cfg {

// Mundo visível, em unidades de jogo (física, fases e câmera usam estas medidas).
constexpr int   LOGICAL_W = 480;
constexpr int   LOGICAL_H = 270;
// Tela em pixels: 640x360 cabe um número exato de vezes em 1280x720 e 1920x1080.
constexpr int   SCREEN_W  = 640;
constexpr int   SCREEN_H  = 360;
constexpr float VIEW      = static_cast<float>(SCREEN_W) / LOGICAL_W; // unidades -> pixels
constexpr int   WINDOW_W  = 1280;
constexpr int   WINDOW_H  = 720;
constexpr float FIXED_DT  = 1.0f / 120.0f;
constexpr float GROUND_Y  = 232.0f;

// Feedback
constexpr float HITSTOP     = 0.04f;
constexpr float FLASH_TIME  = 0.10f;

// Jogador
constexpr float PLAYER_W            = 18.0f;
constexpr float PLAYER_H            = 46.0f;
constexpr float PLAYER_SPEED        = 115.0f;
constexpr float JUMP_VELOCITY       = -420.0f;
constexpr float GRAVITY_UP          = 900.0f;
constexpr float GRAVITY_DOWN        = 1350.0f; // queda mais rápida = pulo responsivo
constexpr float JUMP_CUT            = 0.45f;   // soltar o botão encurta o pulo
constexpr int   PLAYER_START_LIVES  = 4;
constexpr int   PLAYER_MAX_LIVES    = 5;
constexpr float PLAYER_INVULN       = 1.2f;
constexpr float DEPTH_SPEED         = 82.0f;   // andar para o fundo e para a frente
constexpr float Z_MIN               = -24.0f;  // faixa do chão: fundo...
constexpr float Z_MAX               = 28.0f;   // ...e frente da tela
constexpr float HIT_DEPTH           = 14.0f;   // distância máxima em profundidade para acertar
constexpr float CHARGE_TIME         = 0.55f;   // segurar o chute até virar BOMBA
constexpr float CHARGE_WALK         = 0.55f;   // anda mais devagar carregando
constexpr float KICK_TIME           = 0.26f;  // animação do chute
constexpr float SLIDE_TIME          = 0.30f;
constexpr float SLIDE_SPEED         = 290.0f;
constexpr float SLIDE_COOLDOWN      = 0.65f;

// Bola
constexpr float BALL_RADIUS        = 7.0f;
constexpr float BALL_KICK_SPEED    = 410.0f;
constexpr float BALL_AIM_Z         = 100.0f; // chute na diagonal com cima/baixo
constexpr float POWER_SPEED_MULT   = 1.3f;   // BOMBA e bicicleta
constexpr float BALL_KICK_LIFT     = -70.0f;
constexpr float BALL_GRAVITY       = 380.0f;
constexpr float BALL_BOUNCE        = 0.62f;
constexpr float BALL_ROLL_FRICTION = 260.0f;
constexpr float BALL_STOP_SPEED    = 35.0f;
constexpr float BALL_RETURN_START  = 380.0f;
constexpr float BALL_RETURN_ACCEL  = 1400.0f;
constexpr float BALL_RETURN_MAX    = 720.0f;
constexpr float BALL_RECALL_DELAY  = 0.10f;
constexpr int   BALL_DAMAGE        = 1;
constexpr int   FIRE_DAMAGE        = 2;
constexpr float FIRE_SPEED_MULT    = 1.35f;
constexpr float FIRE_DURATION      = 10.0f;

// Inimigos
constexpr int   DEFENDER_HP     = 2;
constexpr int   THROWER_HP      = 2;
constexpr int   MASCOT_HP       = 2;
constexpr float THROW_TELEGRAPH = 0.65f;
constexpr float STUN_TIME       = 1.4f;

// Power-ups e combo
constexpr float TRIPLE_DURATION = 10.0f;
constexpr float BOOST_DURATION  = 8.0f;
constexpr float BOOST_MULT      = 1.4f;
constexpr float COMBO_WINDOW    = 3.0f;
constexpr int   COMBO_MAX_MULT  = 5;

// Mini-boss
constexpr int   MINIBOSS_HP          = 10;
constexpr float MINIBOSS_TELEGRAPH   = 0.70f;
constexpr float MINIBOSS_SLIDE_SPEED = 340.0f;
constexpr float MINIBOSS_VULNERABLE  = 1.5f;

// Capoeirista
constexpr int   CAPOEIRA_HP       = 2;
constexpr float CAPOEIRA_GUARD    = 2.6f;    // depois de devolver uma bola, fica aberto por este tempo

// Adversários do Rio
constexpr int   JUGGLER_HP        = 2;
constexpr float JUGGLER_SHOT      = 235.0f;  // velocidade do chute reto
constexpr int   SKATER_HP         = 1;
constexpr float SKATER_SPEED      = 250.0f;
constexpr int   SURFER_HP         = 2;
constexpr int   SURFER_BOARD      = 3;       // bloqueios até a prancha quebrar
constexpr float SURFER_TURN       = 0.7f;    // tempo para virar para o craque

// Som
constexpr float MUSIC_VOLUME      = 0.14f;   // trilha bem baixa, por baixo dos efeitos
constexpr float AMBIENCE_VOLUME   = 0.10f;
constexpr float MUSIC_FADE        = 1.5f;    // segundos para sumir

// Crianças da praia: chegou muito perto, perdeu a bola por um tempo
constexpr float KID_WARN          = 0.9f;    // aviso antes de tomar: dá tempo de sair
constexpr float KID_HOLD          = 4.0f;    // segundos sem poder chamar a bola
constexpr float KID_REST          = 8.0f;    // até a mesma criança tentar de novo
constexpr float KID_REACH         = 34.0f;   // distância dos lados...
constexpr float KID_LINE          = -10.0f;  // ...e só perto da areia

// Ronda policial: passa pelo fundo e os adversários disfarçam
constexpr float PATROL_FIRST      = 5.0f;
constexpr float PATROL_EVERY      = 30.0f;
constexpr float PATROL_WARN       = 2.4f;    // parado, chamando a atenção
constexpr int   CARD_PENALTY      = 300;     // pontos perdidos no cartão amarelo
constexpr float PATROL_REACH      = 62.0f;

// Goleiro do chefão
constexpr float KEEPER_SPEED      = 48.0f;   // acompanhando o craque
constexpr float KEEPER_DIVE_SPEED = 72.0f;   // indo na bola
constexpr float KEEPER_REACT      = 0.16f;   // demora a perceber o chute
constexpr float KEEPER_DOWN       = 2.8f;    // no chão depois de uma BOMBA
constexpr int   KEEPER_HP         = 24;
constexpr int   GOAL_DAMAGE       = 3;       // cada gol cansa o goleiro
constexpr float GOAL_X            = 440.0f;  // linha do gol na última tela, em z = 0...
constexpr float GOAL_SLOPE        = 0.43f;   // ...inclinada como na pintura do gramado
constexpr float GOAL_HEIGHT       = 84.0f;
constexpr int   BLOCKER_HP        = 3;       // chutes que o zagueiro trava antes de cair
constexpr float BLOCKER_DOWN      = 3.0f;

// Boss
constexpr int   BOSS_HP             = 30;
constexpr float BOSS_TELEGRAPH_P1   = 0.65f;
constexpr float BOSS_TELEGRAPH_P2   = 0.40f;
constexpr float BOSS_SHOT_SPEED_P1  = 230.0f;
constexpr float BOSS_SHOT_SPEED_P2  = 290.0f;

} // namespace cfg
