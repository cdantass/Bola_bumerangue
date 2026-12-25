#pragma once
#include <string>
#include <vector>
#include "raylib.h"

// Partículas, números de dano e avisos grandes. Só visual: não afeta regras.
class Particles {
public:
    void clear() { parts_.clear(); texts_.clear(); bannerTime_ = 0; }
    void update(float dt);
    // Altura do chão (ladeira + profundidade) para os próximos efeitos.
    void setLift(float lift) { lift_ = lift; }

    void sparks(Vector2 p, Color c, int n);
    void dust(Vector2 p, float dirX, int n);
    void smoke(Vector2 p);
    void debris(Vector2 p, Color c);
    void stars(Vector2 p);
    void confetti(float camX, int n);
    void text(Vector2 p, const std::string& s, Color c, int size = 10);
    void banner(const std::string& s, Color c, float time = 0.9f);

    void drawWorld() const;   // dentro da Camera2D
    void drawBanner() const;  // em coordenadas de tela

private:
    enum class Shape { Square, Circle, Star };
    struct Particle { Vector2 pos, vel; float life, maxLife, size, gravity; Color color; Shape shape; float ground = 0; };
    struct FloatText { Vector2 pos; std::string text; Color color; int size; float life; };

    void add(Particle p);

    std::vector<Particle> parts_;
    std::vector<FloatText> texts_;
    std::string bannerText_;
    Color bannerColor_{255, 255, 255, 255};
    float lift_ = 0, bannerTime_ = 0, bannerTotal_ = 1;
};
