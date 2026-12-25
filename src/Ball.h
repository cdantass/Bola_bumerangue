#pragma once
#include <array>
#include "raylib.h"
#include "Constants.h"
#include "Player.h"

enum class BallState { NO_PE, VOANDO, NO_CHAO, VOLTANDO };

class Ball {
public:
    void reset(const Player& p);
    void update(float dt, const Player& p, float camX);
    // power: BOMBA ou bicicleta (mais rápida, atravessa e tira 2). aimZ: velocidade em profundidade.
    bool kick(const Player& p, float aimZ = 0, bool power = false);
    void parry(float dirX);      // defesa do goleiro: a bola sobra sem perigo
    void net() { vel_ = {45.0f, 20.0f}; vz_ = 0; parried_ = true; power_ = false; } // balançou a rede
    bool live() const { return state_ == BallState::VOANDO && !parried_; }
    bool recall();
    // Nas mãos (pés) de outra pessoa: conta como NO_CHAO, mas não dá para pegar nem chamar.
    void hold(Vector2 pos, float z) { state_ = BallState::NO_CHAO; pos_ = pos; z_ = z; vel_ = {0, 0}; vz_ = 0; held_ = true; }
    void release() { held_ = false; pos_.y = cfg::GROUND_Y - cfg::BALL_RADIUS; }
    bool held() const { return held_; }
    void deflect();              // ricocheteia ao acertar um alvo durante o chute
    void ignite() { fireTime_ = cfg::FIRE_DURATION; }
    void draw() const;
    void setSurface(float friction, float bounce, bool bump) { friction_ = friction; bounce_ = bounce; bump_ = bump; }
    bool consumeBounce() { const bool b = bounced_; bounced_ = false; return b; }

    BallState state() const { return state_; }
    const char* stateName() const;
    Vector2 position() const { return pos_; }
    Vector2 velocity() const { return vel_; }
    float z() const { return z_; }
    bool  power() const { return power_ && state_ == BallState::VOANDO; }
    bool  dangerous() const;
    bool  onFire() const { return fireTime_ > 0.0f; }
    float fireTime() const { return fireTime_; }
    int   damage() const { return onFire() || power() ? cfg::FIRE_DAMAGE : cfg::BALL_DAMAGE; }
    // Cada chute/retorno tem um id: cada alvo só é atingido uma vez por id.
    unsigned attackId() const { return attackId_; }

private:
    float speedMult() const { return (onFire() ? cfg::FIRE_SPEED_MULT : 1.0f) * (power() ? cfg::POWER_SPEED_MULT : 1.0f); }

    BallState state_ = BallState::NO_PE;
    Vector2 pos_{0, 0}, vel_{0, 0};
    std::array<Vector2, 6> trail_{};
    unsigned attackId_ = 0;
    float fireTime_ = 0, flightTime_ = 0, returnSpeed_ = 0, spin_ = 0;
    float z_ = 0, vz_ = 0;
    bool  bounced_ = false, bump_ = false, power_ = false, parried_ = false, held_ = false;
    float friction_ = 1.0f, bounce_ = 1.0f;
};
