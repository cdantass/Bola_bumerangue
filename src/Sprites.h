#pragma once
// Spritesheets em pixel art: célula de 128x120 com o pé em (64,112). Um pixel do sprite = um pixel da tela.
#include <string>
#include "raylib.h"
#include "Roster.h"

namespace sprites {
// Linhas das folhas (ordem dos exportadores em tools/).
enum Linha : int { PARADO, CORRIDA, CHUTE, PULO, CARRINHO, PUXAR, DOR, QUEDA, ANDAR, FESTAS, BICICLETA = FESTAS + 6, GARUPA };
constexpr int R_PARADO = 0, R_ANDAR = 1, R_CORRIDA = 2, R_CHUTE = 3, R_DOR = 4, R_QUEDA = 5; // adversários da rua
constexpr int R_GINGA = 6, R_AU = 7, R_MEIALUA = 8;                          // só nas folhas capoeira1..3
// Pixels percorridos por ciclo: o quadro avança pela distância, então o pé não patina.
constexpr int R_ESPECIAL = 6;                                               // rio_*: embaixada, skate ou aceno
constexpr float PASSO_CORRIDA = 78.5f, PASSO_ANDAR = 48.7f;
constexpr float ALTURA = 72.0f;                  // altura visual em unidades do mundo

std::string assetPath(const std::string& file);  // caminho dentro de assets
bool ready();                                    // achou a pasta assets?
Texture2D craque(const Look& look, bool descalco = false, bool festas = false);
Texture2D rua(const std::string& nome);          // adversários da rua e da praia
int quadroPasso(float unidades, float passo, int quadros); // distância no mundo -> quadro
int quadroFesta(Festa f, float t);

void draw(Texture2D t, int linha, int col, Vector2 pe, int facing, bool flash = false, Color tint = WHITE); // no mundo
void drawUi(Texture2D t, int linha, int col, int x, int y, int escala = 1);             // na tela
void ball(Vector2 centro, float giro);
void shadow(float x, float largura = 14.0f);
constexpr Color PLATEIA{186, 196, 216, 255};     // figurantes um tom abaixo: adversários saltam aos olhos
// Texto nítido dentro da câmera do mundo ('px' em pixels de tela), centralizado em x.
void text(const char* s, float x, float y, int px, Color c);
void unload();
} // namespace sprites
