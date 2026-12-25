#pragma once
// Cenários pintados (assets/rio), relevo da fase, viagem de bondinho e mapa do Brasil.
#include "raylib.h"
#include "Roster.h"
#include "StageData.h"

namespace backdrop {
float terrain(Backdrop b, float x);        // quanto o chão desce em x (só visual; a física é plana)
float camY(Backdrop b, float camX);        // descida da câmera para acompanhar o relevo
void  draw(Backdrop b, float camX, float time, bool hype); // fundo inteiro, dentro da câmera
void  cable(float x, float y, const Look* rider);          // bondinho com o cabo; x e y em pixels

void  waiting(float camX, float time);                     // bondinho parado na estação

constexpr float TRAVEL_TIME = 9.0f;        // da estação ao gramado
constexpr float LIFT_X = 3255.0f;          // porta do Elevador Lacerda
constexpr float RODA_X = 1985.0f;          // meio da roda de capoeira
constexpr float BATUQUE_X = 645.0f;        // tambores do largo
Texture2D texture(const char* file);       // imagem de assets, com cache
constexpr float LANDING_X = 160.5f;        // onde o craque pousa no Maracanã (unidades)
void travel(float t, float heroX, float heroZ, float camX, const Look& look); // tela inteira
int   strollers();                         // vendedores andando na areia
float strollerX(int i, float time);        // onde cada um está agora
constexpr float STROLL_Z = -34.0f;
void map();                                // mapa do Brasil, tela inteira
void unload();
} // namespace backdrop
