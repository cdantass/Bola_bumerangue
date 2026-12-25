#include "Ball.h"
#include <algorithm>
#include <cmath>
#include "Sprites.h"

void Ball::reset(const Player& p) {
    // O attackId continua crescendo para não repetir ids já registrados.
    state_ = BallState::NO_PE;
    pos_ = p.foot();
    vel_ = {0, 0};
    z_ = p.z();
    vz_ = 0;
    power_ = parried_ = held_ = false;
    fireTime_ = 0;
    trail_.fill(pos_);
}

bool Ball::kick(const Player& p, float aimZ, bool power) {
    if (state_ != BallState::NO_PE || p.sliding()) return false;
    state_ = BallState::VOANDO;
    power_ = power;
    parried_ = false;
    vz_ = aimZ;
    pos_ = p.foot();
    if (!p.onGround()) pos_.y -= 26.0f; // bicicleta: pega a bola no alto
    vel_ = {p.facing() * cfg::BALL_KICK_SPEED * speedMult(), p.onGround() ? cfg::BALL_KICK_LIFT : 60.0f};
    flightTime_ = 0;
    ++attackId_;
    trail_.fill(pos_);
    return true;
}

bool Ball::recall() {
    if (held_) return false;
    const bool loose = state_ == BallState::NO_CHAO ||
                       (state_ == BallState::VOANDO && flightTime_ >= cfg::BALL_RECALL_DELAY);
    if (!loose) return false;
    state_ = BallState::VOLTANDO;
    power_ = parried_ = false;
    returnSpeed_ = cfg::BALL_RETURN_START;
    ++attackId_;
    return true;
}

void Ball::parry(float dirX) {
    vel_ = {dirX * 150.0f, -190.0f};
    vz_ = vz_ > 0 ? -45.0f : 45.0f;
    parried_ = true;
    power_ = false;
}

void Ball::deflect() {
    if (state_ != BallState::VOANDO || onFire() || power_) return; // fogo e BOMBA atravessam
    vel_.x *= -0.35f;
    vel_.y = -130.0f;
}

bool Ball::dangerous() const {
    if (state_ == BallState::VOLTANDO) return true;
    return state_ == BallState::VOANDO && !parried_ && std::hypot(vel_.x, vel_.y) > 60.0f;
}

void Ball::update(float dt, const Player& p, float camX) {
    fireTime_ = std::max(0.0f, fireTime_ - dt);
    const float r = cfg::BALL_RADIUS;

    for (size_t i = trail_.size() - 1; i > 0; --i) trail_[i] = trail_[i - 1];
    trail_[0] = pos_;

    switch (state_) {
    case BallState::NO_PE:
        spin_ += (p.foot().x - pos_.x) * 0.25f;
        pos_ = p.foot();
        z_ = p.z();
        break;

    case BallState::VOANDO: {
        flightTime_ += dt;
        spin_ += vel_.x * dt * 0.1f;
        vel_.y += cfg::BALL_GRAVITY * dt;
        pos_.x += vel_.x * dt;
        pos_.y += vel_.y * dt;
        z_ += vz_ * dt;
        if (z_ < cfg::Z_MIN || z_ > cfg::Z_MAX) { z_ = std::clamp(z_, cfg::Z_MIN, cfg::Z_MAX); vz_ = -vz_ * 0.5f; }

        // Bordas da arena visível: a bola nunca se perde fora da tela.
        const float minX = camX + r, maxX = camX + cfg::LOGICAL_W - r;
        if (pos_.x < minX) { pos_.x = minX; vel_.x = std::fabs(vel_.x) * 0.55f; }
        if (pos_.x > maxX) { pos_.x = maxX; vel_.x = -std::fabs(vel_.x) * 0.55f; }

        if (pos_.y >= cfg::GROUND_Y - r) {
            pos_.y = cfg::GROUND_Y - r;
            if (vel_.y > 60.0f) {                 // quique
                bounced_ = true;
                vel_.y = -vel_.y * std::min(0.82f, cfg::BALL_BOUNCE * bounce_);
                if (bump_) vel_.y = std::min(vel_.y, -170.0f); // morrinho artilheiro
                vel_.x *= 0.80f;
                vz_ *= 0.6f;
            } else {                              // rolando
                vel_.y = 0;
                if (bump_ && std::fabs(vel_.x) > 80.0f) vel_.y = -140.0f;
                const float slow = cfg::BALL_ROLL_FRICTION * friction_ * dt;
                vel_.x = vel_.x > 0 ? std::max(0.0f, vel_.x - slow) : std::min(0.0f, vel_.x + slow);
                if (std::fabs(vel_.x) < cfg::BALL_STOP_SPEED) {
                    vel_ = {0, 0};
                    vz_ = 0;
                    state_ = BallState::NO_CHAO;
                }
            }
        }
        break;
    }

    case BallState::NO_CHAO:
        if (!held_ && std::fabs(z_ - p.z()) < cfg::HIT_DEPTH && CheckCollisionCircleRec(pos_, r + 2.0f, p.bounds())) state_ = BallState::NO_PE;
        break;

    case BallState::VOLTANDO: {
        const Vector2 t = p.chest();
        const float dx = t.x - pos_.x, dy = t.y - pos_.y, dz = p.z() - z_;
        const float dist = std::hypot(std::hypot(dx, dy), dz);
        returnSpeed_ = std::min(returnSpeed_ + cfg::BALL_RETURN_ACCEL * dt, cfg::BALL_RETURN_MAX);
        const float step = returnSpeed_ * speedMult() * dt;
        spin_ -= dt * 30.0f;
        if (dist <= step + 8.0f) {
            state_ = BallState::NO_PE;
            vel_ = {0, 0};
            pos_ = p.foot();
        } else {
            vel_ = {dx / dist * returnSpeed_, dy / dist * returnSpeed_};
            pos_.x += dx / dist * step;
            pos_.y += dy / dist * step;
            z_ += dz / dist * step;
        }
        break;
    }
    }
}

const char* Ball::stateName() const {
    switch (state_) {
    case BallState::NO_PE:    return "NO PÉ";
    case BallState::VOANDO:   return "VOANDO";
    case BallState::NO_CHAO:  return "NO CHÃO";
    case BallState::VOLTANDO: return "VOLTANDO";
    }
    return "";
}

void Ball::draw() const {
    const float r = cfg::BALL_RADIUS;
    sprites::shadow(pos_.x, 7.0f);
    const bool moving = state_ == BallState::VOANDO || state_ == BallState::VOLTANDO;
    if (moving) {
        const Color tc = onFire() ? ORANGE : power_ ? YELLOW : (state_ == BallState::VOLTANDO ? SKYBLUE : WHITE);
        for (size_t i = 0; i < trail_.size(); ++i)
            DrawCircleV(trail_[i], r - i * 0.6f, Fade(tc, 0.45f - i * 0.06f));
    }
    if (onFire()) DrawCircleV(pos_, r + 3 + std::sin(spin_ * 3) * 1.0f, Fade(RED, 0.75f));
    sprites::ball(pos_, spin_);

    if (state_ == BallState::NO_CHAO && !held_) { // seta indicando que dá para coletar
        const float bob = std::sin(static_cast<float>(GetTime()) * 8.0f) * 2.0f;
        DrawTriangle({pos_.x - 5, pos_.y - 20 + bob}, {pos_.x, pos_.y - 12 + bob},
                     {pos_.x + 5, pos_.y - 20 + bob}, YELLOW);
    }
}
