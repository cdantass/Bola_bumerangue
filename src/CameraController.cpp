#include "CameraController.h"
#include <algorithm>
#include <cmath>

void CameraController::reset(const StageConfig& stage, int arena) {
    stage_ = &stage;
    arena_ = arena;
    x_ = stage.arenas[arena].camX;
    shake_ = 0;
}

bool CameraController::update(float dt, float playerX, bool canAdvance) {
    shake_ = std::max(0.0f, shake_ - 20.0f * dt); // intensidade decai
    clock_ += dt;
    if (!canAdvance || lastArena()) return false;

    const float next = stage_->arenas[arena_ + 1].camX;
    const float target = std::min(playerX - cfg::LOGICAL_W * 0.4f, next);
    if (target > x_) x_ = std::min(target, x_ + 220.0f * dt);
    if (x_ >= next - 0.01f) {
        x_ = next;
        ++arena_;
        return true;
    }
    return false;
}

Vector2 CameraController::shakeOffset() const {
    return {std::sin(clock_ * 97.0f) * shake_, std::cos(clock_ * 131.0f) * shake_ * 0.7f};
}
