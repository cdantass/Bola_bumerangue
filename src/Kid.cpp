#include "Kid.h"
#include <algorithm>
#include <cmath>
#include "Enemy.h"
#include "Sprites.h"

namespace { constexpr float PASSO = 0.6f; } // perna curta: passada menor que a dos adultos

Kid::Kid(const Family& f) : pos{f.x + 24, cfg::GROUND_Y}, z(kids::HOME_Z), homeX_(f.x + 24), kid_(f.kid) {}

Vector2 Kid::ball() const {
    return {pos.x + dir_ * 10.0f, cfg::GROUND_Y - cfg::BALL_RADIUS - std::fabs(std::sin(walked_ * 0.12f)) * 4};
}

Kid::Act Kid::update(float dt, Vector2 hero, float heroZ, bool canSteal, float camX) {
    idle_ += dt;
    rest_ = std::max(0.0f, rest_ - dt);
    moving_ = false;
    const float before = pos.x, beforeZ = z;
    Act act = Act::Nada;
    if (hold_ > 0) {                    // vai e volta driblando na frente da família
        const float t = cfg::KID_HOLD - hold_;
        const float goal = std::clamp(homeX_ + std::sin(t * 2.4f) * 62, camX + 20, camX + cfg::LOGICAL_W - 20);
        pos.x += std::clamp(goal - pos.x, -170.0f * dt, 170.0f * dt);
        z = std::clamp(z + 40.0f * dt, kids::HOME_Z, -14.0f + std::sin(t * 3) * 8);
        moving_ = true;
        if ((hold_ -= dt) <= 0) { hold_ = 0; rest_ = cfg::KID_REST; act = Act::Soltou; }
    } else if (std::fabs(pos.x - homeX_) > 2 || z > kids::HOME_Z + 1) { // devolveu: corre para a família
        pos.x += std::clamp(homeX_ - pos.x, -120.0f * dt, 120.0f * dt);
        z = std::max(kids::HOME_Z, z - 50.0f * dt);
        moving_ = true;
    } else {
        dir_ = hero.x >= pos.x ? 1 : -1; // acompanha o craque com o olhar
        const bool near = canSteal && rest_ <= 0 && pos.x > camX + 20 && std::fabs(hero.x - pos.x) < cfg::KID_REACH && heroZ < cfg::KID_LINE;
        if (!near) warn_ = 0;           // saiu a tempo: a criança desiste
        else if (warn_ <= 0) { warn_ = cfg::KID_WARN; act = Act::Avisou; }
        else if ((warn_ -= dt) <= 0) { warn_ = 0; hold_ = cfg::KID_HOLD; act = Act::Tomou; }
    }
    if (std::fabs(pos.x - before) > 0.05f) dir_ = pos.x > before ? 1 : -1;
    walked_ += std::hypot(pos.x - before, z - beforeZ);
    return act;
}

void Kid::draw() const {
    namespace sp = sprites;
    if (warn_ > 0) {                    // área de alcance na calçada, enchendo até o bote
        const float full = 1 - warn_ / cfg::KID_WARN, y = pos.y + 17;
        const Color c = static_cast<int>(idle_ * 12) % 2 ? RED : ORANGE;
        DrawEllipse(static_cast<int>(pos.x), static_cast<int>(y), cfg::KID_REACH * full, 11 * full, Fade(c, 0.4f));
        for (int i = 0; i < 2; ++i) DrawEllipseLines(static_cast<int>(pos.x), static_cast<int>(y), cfg::KID_REACH - i, 11.0f - i, c);
    }
    sp::shadow(pos.x, 10);
    const int row = moving_ ? sp::R_CORRIDA : sp::R_PARADO;
    const int col = moving_ ? sp::quadroPasso(walked_, sp::PASSO_CORRIDA * PASSO, 10) : static_cast<int>(idle_ * 6) % 6;
    sp::draw(sp::rua("rio_crianca" + std::to_string(kid_)), row, col, {pos.x, pos.y - (warn_ > 0 ? std::fabs(std::sin(idle_ * 14)) * 7 : 0.0f)}, dir_);
    if (warn_ > 0) {                    // balão com exclamação
        const float y = pos.y - 88;
        DrawCircleV({pos.x, y}, 13, {30, 20, 34, 255});
        DrawTriangle({pos.x - 6, y + 10}, {pos.x, y + 21}, {pos.x + 6, y + 10}, {30, 20, 34, 255});
        DrawCircleV({pos.x, y}, 11.5f, RAYWHITE);
        DrawTriangle({pos.x - 4, y + 10}, {pos.x, y + 18}, {pos.x + 4, y + 10}, RAYWHITE);
        DrawRectangleRec({pos.x - 2, y - 8, 4, 10}, RED);
        DrawRectangleRec({pos.x - 2, y + 4, 4, 4}, RED);
    }
    if (hold_ > 0) sp::text(TextFormat("%d", static_cast<int>(std::ceil(hold_))), pos.x, pos.y - 74, 20, YELLOW);
}

void kids::drawParent(const Family& f, float time) {
    sprites::shadow(f.x);
    sprites::draw(sprites::rua("rio_povo"), f.parent, 8 + static_cast<int>(time * 3 + f.x) % 4, {f.x, cfg::GROUND_Y}, 1, false, sprites::PLATEIA);
}
