#pragma once
// Cenários, clima e filtros de transmissão. Tudo procedural, sem arquivos.
#include "StageData.h"

namespace scenery {
// Desenha o fundo e o chão em coordenadas de tela.
void draw(Scenery s, const StagePalette& p, float camX, float time, bool hype);
void zones(const StageConfig& st, float camX);           // gelo, poças, morrinhos
void weather(Weather w, Region r, float camX, float time); // na frente dos personagens
void filter(const ScreenFilter& f, float time);
}
