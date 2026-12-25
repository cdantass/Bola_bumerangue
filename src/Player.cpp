#include "Player.h"
#include <algorithm>
#include <cmath>
#include "Sprites.h"

void Player::reset(float x) {
    const Look keep = look_;
    *this = Player();
    look_ = keep;
    pos_ = {x, cfg::GROUND_Y};
}

void Player::update(const Input& controls, float dt, float camX) {
    const Input in = celebrating_ ? Input{} : controls; // comemorando não obedece aos botões
    if (celebrating_ && onGround_) celebration_ += dt;
    kick_          = std::max(0.0f, kick_ - dt);
    recall_        = std::max(0.0f, recall_ - dt);
    idle_         += dt;
    invuln_        = std::max(0.0f, invuln_ - dt);
    stagger_       = std::max(0.0f, stagger_ - dt);
    flash_         = std::max(0.0f, flash_ - dt);
    slideCooldown_ = std::max(0.0f, slideCooldown_ - dt);

    boost_         = std::max(0.0f, boost_ - dt);

    const int axis = (in.right ? 1 : 0) - (in.left ? 1 : 0);

    if (stagger_ <= 0.0f) {
        if (in.slide && onGround_ && !sliding() && slideCooldown_ <= 0.0f) {
            if (axis != 0) facing_ = axis;
            slideTime_ = cfg::SLIDE_TIME;
            slideCooldown_ = cfg::SLIDE_COOLDOWN;
        }
        if (sliding()) {
            vel_.x = facing_ * cfg::SLIDE_SPEED;
        } else {
            const float pace = (boost_ > 0 ? cfg::BOOST_MULT : 1.0f) * (charge_ > 0 ? cfg::CHARGE_WALK : 1.0f);
            const float wanted = axis * cfg::PLAYER_SPEED * pace;
            const float dz = ((in.down ? 1 : 0) - (in.up ? 1 : 0)) * cfg::DEPTH_SPEED * pace * dt;
            z_ = std::clamp(z_ + dz, cfg::Z_MIN, cfg::Z_MAX);
            if (axis == 0) walked_ += std::fabs(dz) * 1.2f;
            depthMove_ = dz != 0 ? 0.08f : std::max(0.0f, depthMove_ - dt);
            if (traction_ >= 1.0f || !onGround_) vel_.x = wanted;
            else vel_.x += (wanted - vel_.x) * std::min(1.0f, traction_ * traction_ * 14.0f * dt); // gelo
            if (axis != 0) facing_ = axis;
        }
        if (in.jump && onGround_) {
            vel_.y = cfg::JUMP_VELOCITY;
            onGround_ = false;
            slideTime_ = 0.0f;
        }
        if (!in.jumpHeld && !in.jump && vel_.y < cfg::JUMP_VELOCITY * cfg::JUMP_CUT)
            vel_.y = cfg::JUMP_VELOCITY * cfg::JUMP_CUT;
    }
    slideTime_ = std::max(0.0f, slideTime_ - dt);

    vel_.y += (vel_.y < 0 ? cfg::GRAVITY_UP : cfg::GRAVITY_DOWN) * dt;
    pos_.x += vel_.x * dt;
    pos_.y += vel_.y * dt;

    if (pos_.y >= cfg::GROUND_Y) {
        pos_.y = cfg::GROUND_Y;
        vel_.y = 0.0f;
        onGround_ = true;
    }
    pos_.x = std::clamp(pos_.x, camX + 9.0f, camX + cfg::LOGICAL_W - 9.0f);
    walked_ += std::fabs(vel_.x) * dt;
}

bool Player::hurt(float knockDir) {
    if (invuln_ > 0.0f || sliding() || celebrating_ || lives_ <= 0) return false;
    --lives_;
    invuln_ = cfg::PLAYER_INVULN;
    stagger_ = 0.22f;
    flash_ = cfg::FLASH_TIME;
    vel_ = {knockDir * 130.0f, -170.0f};
    onGround_ = false;
    return true;
}

void Player::heal() { lives_ = std::min(lives_ + 1, cfg::PLAYER_MAX_LIVES); }

Rectangle Player::bounds() const {
    if (sliding()) return {pos_.x - 19, pos_.y - 22, 38, 22};
    return {pos_.x - cfg::PLAYER_W / 2, pos_.y - cfg::PLAYER_H, cfg::PLAYER_W, cfg::PLAYER_H};
}

Vector2 Player::foot() const {
    // Correndo, a bola vai e volta na frente do pé a cada passada.
    const float stride = walked_ * cfg::VIEW / (sprites::PASSO_CORRIDA / 2);
    const bool dribbling = onGround_ && std::fabs(vel_.x) > 5.0f;
    const float reach = sliding() ? 28.0f : 17.0f + (dribbling ? 8.0f * std::sin((stride - std::floor(stride)) * PI) : 0.0f);
    return {pos_.x + facing_ * reach, pos_.y - cfg::BALL_RADIUS};
}

Vector2 Player::chest() const { return {pos_.x, pos_.y - 24.0f}; }

void Player::draw() const {
    // Pisca durante a invencibilidade pós-dano.
    if (invuln_ > 0.0f && flash_ <= 0.0f && static_cast<int>(invuln_ * 14) % 2 == 0) return;

    namespace sp = sprites;
    int row = sp::PARADO, col = static_cast<int>(idle_ * 7) % 6;
    if (celebrating_ && onGround_) { row = sp::FESTAS + static_cast<int>(look_.festa); col = sp::quadroFesta(look_.festa, celebration_); }
    else if (lives_ <= 0) { row = sp::QUEDA; col = 3; }
    else if (stagger_ > 0) { row = sp::DOR; col = stagger_ > 0.11f ? 0 : 1; }
    else if (sliding()) { row = sp::CARRINHO; col = slideTime_ > cfg::SLIDE_TIME * 0.8f ? 0 : slideTime_ > cfg::SLIDE_TIME * 0.2f ? 1 : 2; }
    else if (kick_ > 0 && bicycle_) { row = sp::BICICLETA; col = std::min(3, static_cast<int>((1.0f - kick_ / (cfg::KICK_TIME * 1.5f)) * 4)); }
    else if (kick_ > 0) { row = sp::CHUTE; col = 2 + std::min(3, static_cast<int>((1.0f - kick_ / cfg::KICK_TIME) * 4)); }
    else if (charge_ > 0 && onGround_ && std::fabs(vel_.x) < 5) { row = sp::CHUTE; col = 1; }
    else if (recall_ > 0) { row = sp::PUXAR; col = recall_ > 0.15f ? 0 : 1; }
    else if (!onGround_) { row = sp::PULO; col = vel_.y < -260 ? 0 : vel_.y < 60 ? 1 : vel_.y < 260 ? 2 : 3; }
    else if (std::fabs(vel_.x) > 5 || depthMove_ > 0) { row = sp::CORRIDA; col = sp::quadroPasso(walked_, sp::PASSO_CORRIDA, 10); }

    sp::shadow(pos_.x);
    if (charge_ > 0.15f) { // força do chute
        const bool full = charge_ >= 1.0f;
        DrawRectangleRec({pos_.x - 16, cfg::GROUND_Y + 5, 32, 4}, BLACK);
        DrawRectangleRec({pos_.x - 15, cfg::GROUND_Y + 6, 30 * charge_, 2}, full ? (static_cast<int>(idle_ * 16) % 2 ? RED : YELLOW) : ORANGE);
    }
    if (sliding())
        for (int i = 1; i <= 3; ++i)
            DrawCircleV({pos_.x - facing_ * (20.0f + i * 9), pos_.y - 2}, 5.0f - i, Fade(BEIGE, 0.7f));
    sp::draw(sp::craque(look_, barefoot_, true), row, col, pos_, celebrating_ ? 1 : facing_, flash_ > 0.0f);
}
