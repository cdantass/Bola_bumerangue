#pragma once
#include "raylib.h"
#include "StageData.h"

// Câmera estilo Metal Slug: trava na arena e só avança para a direita.
class CameraController {
public:
    void reset(const StageConfig& stage, int arena);
    // canAdvance = arena limpa E bola NO_PE.
    // Retorna true no quadro em que a próxima arena é alcançada.
    bool update(float dt, float playerX, bool canAdvance);
    void shake(float pixels) { if (pixels > shake_) shake_ = pixels; }

    float x() const { return x_; }
    int   arena() const { return arena_; }
    bool  lastArena() const { return arena_ + 1 >= static_cast<int>(stage_->arenas.size()); }
    Vector2 shakeOffset() const;

private:
    const StageConfig* stage_ = nullptr;
    float x_ = 0, shake_ = 0, clock_ = 0;
    int   arena_ = 0;
};
