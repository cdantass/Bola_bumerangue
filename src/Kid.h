#pragma once
// Crianças de Copacabana: ficam olhando o jogo ao lado da família e, se o craque chega muito perto, tomam a bola.
#include "raylib.h"
#include "StageData.h"

class Kid {
public:
    enum class Act { Nada, Avisou, Tomou, Soltou };
    explicit Kid(const Family& f);
    // canSteal: a bola está no pé do craque e nenhuma outra criança está com ela.
    Act  update(float dt, Vector2 hero, float heroZ, bool canSteal, float camX);
    bool warning() const { return warn_ > 0; }
    bool hasBall() const { return hold_ > 0; }
    float holdLeft() const { return hold_; }
    Vector2 ball() const;               // bola no pé da criança
    void draw() const;
    Vector2 pos;
    float z;

private:
    float homeX_, hold_ = 0, warn_ = 0, rest_ = 0, walked_ = 0, idle_ = 0;
    int kid_, dir_ = -1;
    bool moving_ = false;
};

namespace kids {
constexpr float HOME_Z = -33.0f;        // na beira da areia, atrás da faixa de jogo
void drawParent(const Family& f, float time);
}
