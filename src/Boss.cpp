#include "Boss.h"
#include <algorithm>
#include <cmath>
#include "Sprites.h"

// ------------------------------------------------------------------ Mini-boss
MiniBoss::MiniBoss(float x, int life) {
    pos.x = x;
    width = 24;
    height = 54;
    hp = maxHp = life;
}

Rectangle MiniBoss::bounds() const {
    if (state_ == State::Slide) return {pos.x - 26, pos.y - 24, 52, 24};
    return Actor::bounds();
}

void MiniBoss::update(float dt, Vector2 playerPos, float playerZ, float camX) {
    const float before = pos.x;
    think(dt, playerPos, playerZ, camX);
    walked_ += std::fabs(pos.x - before);
}

void MiniBoss::think(float dt, Vector2 playerPos, float playerZ, float camX) {
    flash = std::max(0.0f, flash - dt);
    anim_ += dt * 8.0f;
    timer_ -= dt;
    const float minX = camX + 22, maxX = camX + cfg::LOGICAL_W - 22;
    const int toPlayer = playerPos.x >= pos.x ? 1 : -1;

    switch (state_) {
    case State::Enter:
        pos.x -= 90.0f * dt;
        if (pos.x <= camX + 400) go(State::Stalk, 0.8f);
        break;
    case State::Stalk:
        dir_ = toPlayer;
        z = approachZ(z, playerZ, 36.0f * dt);
        if (std::fabs(playerPos.x - pos.x) > 90) pos.x += dir_ * 45.0f * dt;
        if (timer_ <= 0) go(State::Telegraph, cfg::MINIBOSS_TELEGRAPH);
        break;
    case State::Telegraph: // direção travada no início do aviso
        if (timer_ <= 0) go(State::Slide, 1.0f);
        break;
    case State::Slide:
        pos.x += dir_ * cfg::MINIBOSS_SLIDE_SPEED * dt;
        if (timer_ <= 0 || pos.x <= minX || pos.x >= maxX)
            go(State::Vulnerable, cfg::MINIBOSS_VULNERABLE);
        break;
    case State::Vulnerable:
        if (timer_ <= 0) go(State::Stalk, 1.0f);
        break;
    }
    if (state_ != State::Enter) pos.x = std::clamp(pos.x, minX, maxX);
}

void MiniBoss::draw() const {
    namespace sp = sprites;
    const float x = pos.x, y = pos.y;
    if (state_ == State::Telegraph) {
        // Faixa de aviso no chão apontando o carrinho.
        const Color warn = static_cast<int>(timer_ * 14) % 2 ? RED : YELLOW;
        for (int i = 1; i <= 7; ++i) {
            const float ax = x + dir_ * (10.0f + i * 22);
            DrawTriangle({ax, y - 1}, {ax + dir_ * 10.0f, y - 6}, {ax, y - 11}, Fade(warn, 0.8f));
            DrawTriangle({ax, y - 11}, {ax + dir_ * 10.0f, y - 6}, {ax, y - 1}, Fade(warn, 0.8f));
        }
        sp::text("!!", x, y - sp::ALTURA - 22, 20, warn);
    }
    int row = sp::ANDAR, col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8);
    if (state_ == State::Telegraph) { row = sp::PULO; col = 0; }
    if (state_ == State::Slide) { row = sp::CARRINHO; col = 1; }
    if (state_ == State::Vulnerable) { row = sp::DOR; col = static_cast<int>(anim_ * 0.5f) % 2; }
    sp::shadow(x, 16);
    sp::draw(sp::craque(roster::ramos()), row, col, pos, dir_, flash > 0);
    if (state_ == State::Vulnerable) {
        for (int i = 0; i < 3; ++i) {
            const float a = anim_ * 0.7f + i * 2.09f;
            DrawCircleV({x + std::cos(a) * 16, y - sp::ALTURA - 4 + std::sin(a) * 4}, 2.5f, YELLOW);
        }
        sp::text("AGORA!", x, y - sp::ALTURA - 26, 10, LIME);
    }
}

// ----------------------------------------------------------------------- Boss
namespace {
const Look& lookFor(BossKind k) {
    switch (k) {
    case BossKind::FENOMENO:   return roster::fenomeno();
    case BossKind::VIKINGAO:   return roster::viking();
    case BossKind::LEVANDOGOL: return roster::levandogol();
    case BossKind::ZAGUEIRAO:  return roster::zagueirao();
    case BossKind::DANTAO:     return roster::dantao();
    default:                   return roster::messi();
    }
}

void dizzy(Vector2 c, float t) { // estrelinhas de quem caiu
    for (int i = 0; i < 3; ++i) {
        const float a = t * 6 + i * 2.09f;
        DrawCircleV({c.x + std::cos(a) * 11, c.y + std::sin(a) * 3}, 2, YELLOW);
    }
}
}

Boss::Boss(float x, BossKind kind) : kind_(kind) {
    pos.x = x;
    width = 22;
    height = 54;
    // Cada craque tem o seu repertório, inspirado no estilo de jogo.
    switch (kind) {
    case BossKind::FENOMENO:   maxHp = 22; pattern_ = {Attack::Arrancada, Attack::Rasteiro}; break;
    case BossKind::ZAGUEIRAO:  maxHp = cfg::BLOCKER_HP; pattern_ = {Attack::Arrancada, Attack::Rasteiro, Attack::Arrancada, Attack::Pulo}; break;
    case BossKind::DANTAO:     maxHp = cfg::BLOCKER_HP; pattern_ = {Attack::Pulo, Attack::Arrancada, Attack::Chuva, Attack::Rasteiro}; break;
    case BossKind::VIKINGAO:   maxHp = 26; pattern_ = {Attack::Rasteiro, Attack::Pulo}; break;
    case BossKind::LEVANDOGOL: maxHp = 26; pattern_ = {Attack::Chuva, Attack::Rasteiro}; break;
    default:                   maxHp = 32; pattern_ = {Attack::Rasteiro, Attack::Arrancada, Attack::Pulo, Attack::Chuva}; break;
    }
    hp = maxHp;
}

Rectangle Boss::bounds() const {
    if (guarded(kind_) && state_ == State::Dashing) return {pos.x - 26, pos.y - 26, 52, 26}; // carrinho
    return Actor::bounds();
}

bool Boss::consumeLanding() {
    const bool l = landed_;
    landed_ = false;
    return l;
}

void Boss::fall() {
    hp = maxHp;
    pos.y = cfg::GROUND_Y;
    lobPending_ = false;
    rainLeft_ = 0;
    go(State::Fallen, cfg::BLOCKER_DOWN);
}

void Boss::enrage() {
    if (phase2_ || state_ == State::Jumping) return;
    phase2_ = true;
    rainLeft_ = 0;
    lobPending_ = false;
    shots_.clear();
    go(State::PhaseChange, 1.2f);
}

// Fica entre o craque e o gol. É mais lento de lado: dá para driblar trocando de linha.
void Boss::mark(float dt, Vector2 playerPos, float playerZ, float minX, float maxX) {
    returning_ = pos.x < playerPos.x + 24;              // ficou para trás: volta correndo, sem machucar
    const float goal = std::clamp(playerPos.x + 105, minX + 150, maxX);
    const float speed = (returning_ ? 135.0f : phase2_ ? 80.0f : 60.0f) * dt;
    pos.x += std::clamp(goal - pos.x, -speed, speed);
    if (returning_ && pos.x < playerPos.x) dir_ = 1;
    z = approachZ(z, playerZ, (phase2_ ? 48.0f : 38.0f) * dt);
}

float Boss::shockRadius() const {
    return (phase2_ ? 68.0f : 56.0f) + (kind_ == BossKind::VIKINGAO ? 16.0f : 0.0f);
}

void Boss::fireLow() {
    float speed = phase2_ ? cfg::BOSS_SHOT_SPEED_P2 : cfg::BOSS_SHOT_SPEED_P1;
    if (kind_ == BossKind::VIKINGAO) speed *= 1.3f; // canhão
    Shot s{{pos.x + dir_ * 24.0f, cfg::GROUND_Y - Shot::RADIUS}, {dir_ * speed, 0}};
    s.z = z;
    shots_.push_back(s);
}

void Boss::fireLob(float targetX, float targetZ) {
    const float t = 0.9f, g = 500.0f;
    const Vector2 from{pos.x, pos.y - 50};
    Shot s{from, {(targetX - from.x) / t,
                  (cfg::GROUND_Y - Shot::RADIUS - from.y - 0.5f * g * t * t) / t}};
    s.lob = true;
    s.targetX = targetX;
    s.z = z;
    s.targetZ = targetZ;
    s.vz = (targetZ - z) / t;
    shots_.push_back(s);
}

void Boss::updateShots(float dt, float camX) {
    for (auto& s : shots_) {
        if (s.lob) s.vel.y += 500.0f * dt;
        s.pos.x += s.vel.x * dt;
        s.pos.y += s.vel.y * dt;
        s.z += s.vz * dt;
        if (s.pos.x < camX - 10 || s.pos.x > camX + cfg::LOGICAL_W + 10) s.alive = false;
        if (s.lob && s.vel.y > 0 && s.pos.y >= cfg::GROUND_Y - Shot::RADIUS) s.alive = false;
    }
    shots_.erase(std::remove_if(shots_.begin(), shots_.end(), [](const Shot& s) { return !s.alive; }),
                 shots_.end());
}

void Boss::update(float dt, Vector2 playerPos, float playerZ, float camX) {
    const float before = pos.x;
    think(dt, playerPos, playerZ, camX);
    walked_ += std::fabs(pos.x - before);
}

void Boss::think(float dt, Vector2 playerPos, float playerZ, float camX) {
    flash = std::max(0.0f, flash - dt);
    shock_ = std::max(0.0f, shock_ - dt);
    anim_ += dt * (phase2_ ? 13.0f : 9.0f);
    updateShots(dt, camX);

    const float minX = camX + 24, maxX = camX + cfg::LOGICAL_W - (guarded(kind_) ? 92 : 40); // na frente do gol
    const float tele = phase2_ ? cfg::BOSS_TELEGRAPH_P2 : cfg::BOSS_TELEGRAPH_P1;

    if (!guarded(kind_) && hp <= maxHp / 2) enrage();
    if (state_ != State::Idle) returning_ = false;

    timer_ -= dt;
    switch (state_) {
    case State::Enter:
        pos.x -= 70.0f * dt;
        if (pos.x <= camX + 390) go(State::Idle, 0.9f);
        break;

    case State::Idle: {
        dir_ = playerPos.x >= pos.x ? 1 : -1;
        if (guarded(kind_)) mark(dt, playerPos, playerZ, minX, maxX);
        else {
            const float dist = std::fabs(playerPos.x - pos.x);
            const float speed = phase2_ ? 75.0f : 48.0f;
            z = approachZ(z, playerZ, (phase2_ ? 46.0f : 32.0f) * dt);
            if (dist > 190) pos.x += dir_ * speed * dt;
            if (dist < 100) pos.x -= dir_ * speed * dt;
        }
        pos.x = std::clamp(pos.x, minX, maxX);
        if (timer_ > 0 || returning_) break;
        switch (pattern_[next_++ % pattern_.size()]) {
        case Attack::Rasteiro:  go(State::TelegraphShot, tele); break;
        case Attack::Pulo:
            jumpTo_ = std::clamp(playerPos.x, minX, maxX); // alvo travado no aviso
            jumpToZ_ = playerZ;
            go(State::TelegraphJump, tele + 0.05f);
            break;
        case Attack::Arrancada: go(State::TelegraphDash, tele + 0.15f); break;
        case Attack::Chuva:     go(State::TelegraphRain, tele); break;
        }
        break;
    }

    case State::TelegraphShot:
        if (timer_ <= 0) {
            fireLow();
            if (phase2_) { lobPending_ = true; go(State::Shooting, 0.45f); }
            else go(State::Recover, 0.9f);
        }
        break;

    case State::Shooting: // fase 2: segundo passe
        if (lobPending_ && timer_ <= 0.15f) {
            fireLob(std::clamp(playerPos.x, minX, maxX), playerZ);
            lobPending_ = false;
        }
        if (timer_ <= 0) go(State::Recover, 0.8f);
        break;

    case State::TelegraphDash:
        if (timer_ <= 0) go(State::Dashing, 1.3f);
        break;

    case State::Dashing: // arrancada com pedaladas até a borda: pule por cima
        pos.x += dir_ * (phase2_ ? 330.0f : 260.0f) * dt;
        if (timer_ <= 0 || pos.x <= minX || pos.x >= maxX) {
            pos.x = std::clamp(pos.x, minX, maxX);
            go(State::Recover, phase2_ ? 0.9f : 1.3f);
        }
        break;

    case State::TelegraphRain:
        if (timer_ <= 0) { rainLeft_ = phase2_ ? 4 : 3; go(State::Raining, 0.0f); }
        break;

    case State::Raining:
        if (timer_ <= 0) {
            if (rainLeft_-- > 0) { fireLob(std::clamp(playerPos.x, minX, maxX), playerZ); timer_ = phase2_ ? 0.34f : 0.5f; }
            else go(State::Recover, 1.0f);
        }
        break;

    case State::TelegraphJump:
        if (timer_ <= 0) {
            jumpFrom_ = pos.x;
            go(State::Jumping, phase2_ ? 0.65f : 0.8f);
        }
        break;

    case State::Jumping: {
        const float t = std::clamp(1.0f - timer_ / duration_, 0.0f, 1.0f);
        pos.x = jumpFrom_ + (jumpTo_ - jumpFrom_) * t;
        z = approachZ(z, jumpToZ_, 110.0f * dt);
        pos.y = cfg::GROUND_Y - std::sin(t * PI) * 115.0f;
        if (timer_ <= 0) {
            pos.y = cfg::GROUND_Y;
            landed_ = true;
            shock_ = 0.28f;
            shockX_ = pos.x;
            go(State::Recover, phase2_ ? 0.8f : 1.1f);
        }
        break;
    }

    case State::Recover:
    case State::PhaseChange:
    case State::Fallen:
        if (timer_ <= 0) go(State::Idle, (phase2_ ? 0.45f : 0.8f) + (guarded(kind_) ? 0.8f : 0.0f));
        break;
    case State::Beaten: // sai de perto, de cabeça baixa, enquanto o craque comemora
        dir_ = playerPos.x >= pos.x ? -1 : 1;
        if (std::fabs(playerPos.x - pos.x) < 130) pos.x = std::clamp(pos.x + dir_ * 70.0f * dt, camX - 40, camX + cfg::LOGICAL_W);
        break;
    }
}

void Boss::drawWarnings(float camX) const {
    const Color warn = static_cast<int>(anim_ * 2) % 2 ? RED : YELLOW;
    if (state_ == State::TelegraphShot || state_ == State::TelegraphDash) {
        const float from = dir_ > 0 ? pos.x : camX;
        const float len = dir_ > 0 ? camX + cfg::LOGICAL_W - pos.x : pos.x - camX;
        const float h = state_ == State::TelegraphDash ? 40.0f : 14.0f;
        DrawRectangleRec({from, cfg::GROUND_Y - h, len, h}, Fade(warn, 0.35f));
    }
    if (state_ == State::TelegraphJump || state_ == State::Jumping) // onde vai cair
        DrawEllipse(static_cast<int>(jumpTo_), static_cast<int>(cfg::GROUND_Y + jumpToZ_ - z), shockRadius(), 20, Fade(warn, 0.5f));
}

void Boss::draw() const {
    namespace sp = sprites;
    const bool white = flash > 0 || (state_ == State::PhaseChange && static_cast<int>(timer_ * 12) % 2);
    const float x = pos.x, top = pos.y - sp::ALTURA;
    int row = sp::PARADO, col = static_cast<int>(anim_ * 0.8f) % 6;
    switch (state_) {
    case State::Enter:
    case State::Idle:          row = sp::ANDAR; col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8); break;
    case State::Dashing:
        if (guarded(kind_)) { row = sp::CARRINHO; col = 1; break; }
        row = sp::CORRIDA;
        col = sp::quadroPasso(walked_, sp::PASSO_CORRIDA, 10);
        break;
    case State::TelegraphShot:
    case State::TelegraphRain: row = sp::CHUTE; col = 1; break;
    case State::Shooting:
    case State::Raining:       row = sp::CHUTE; col = 3 + static_cast<int>(anim_) % 3; break;
    case State::TelegraphJump:
    case State::TelegraphDash: row = sp::PULO; col = 0; break;
    case State::Jumping:       row = sp::PULO; col = timer_ > duration_ * 0.4f ? 1 : 2; break;
    case State::PhaseChange:   row = sp::DOR; col = static_cast<int>(timer_ * 6) % 2; break;
    case State::Fallen:        row = sp::QUEDA; col = 3; break;
    case State::Beaten:        row = sp::ANDAR; col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8); break;
    case State::Recover:       break;
    }
    sp::shadow(x, 16);
    sp::draw(sp::craque(lookFor(kind_)), row, col, pos, dir_, white);

    if (state_ == State::TelegraphShot || state_ == State::TelegraphJump ||
        state_ == State::TelegraphDash || state_ == State::TelegraphRain)
        sp::text("!", x, top - 28, 30, static_cast<int>(anim_ * 2) % 2 ? RED : YELLOW);
    if (state_ == State::Fallen) dizzy({x - dir_ * 24.0f, pos.y - 34}, anim_ * 0.1f);
    if (state_ == State::TelegraphShot) DrawCircleV({x + dir_ * 24.0f, pos.y - 6}, 6, ORANGE);
    if (state_ == State::TelegraphRain) DrawCircleV({x + dir_ * 20.0f, top + 6}, 6, ORANGE);
    if (state_ == State::PhaseChange) sp::text("FASE 2!", x, top - 20, 10, ORANGE);

    if (shock_ > 0) {
        const float k = 1.0f - shock_ / 0.28f;
        const float r = shockRadius() * k;
        DrawRectangleRec({shockX_ - r - 4, cfg::GROUND_Y - 14 * (1 - k), 8, 14 * (1 - k)}, BEIGE);
        DrawRectangleRec({shockX_ + r - 4, cfg::GROUND_Y - 14 * (1 - k), 8, 14 * (1 - k)}, BEIGE);
    }
}

// -------------------------------------------------------------------- Goleiro
Keeper::Keeper(float goalX, BossKind blocker) : tall_(blocker == BossKind::DANTAO), goalX_(goalX) {
    pos.x = goalX_ - 7;
    width = 26; // braços abertos
    height = 56;
    hp = maxHp = cfg::KEEPER_HP;
}

const char* Keeper::name() const { return (tall_ ? roster::dida() : roster::goleiro()).name.c_str(); }

void Keeper::update(float dt, float playerZ, bool shot, float ballZ) {
    flash = std::max(0.0f, flash - dt);
    save_ = std::max(0.0f, save_ - dt);
    anim_ += dt;
    shotTime_ = shot ? shotTime_ + dt : 0.0f;
    diving_ = false;
    if (down_ > 0) down_ -= dt;
    if (!guarding()) return;
    // Sem chute, acompanha o craque; com chute, demora um instante e vai na bola.
    const float before = z;
    if (!shot) z = approachZ(z, std::clamp(playerZ, -17.0f, 21.0f), cfg::KEEPER_SPEED * dt);
    else if (shotTime_ > cfg::KEEPER_REACT) {
        z = approachZ(z, ballZ, cfg::KEEPER_DIVE_SPEED * (tall_ ? 1.12f : 1.0f) * (tired() ? 1.25f : 1.0f) * dt);
        diving_ = std::fabs(ballZ - z) > 4;
    }
    pos.x = goalX_ + z * cfg::GOAL_SLOPE - 7;
    walked_ += std::fabs(z - before);
}

void Keeper::draw() const {
    namespace sp = sprites;
    const bool fallen = down_ > 0 || !alive();
    int row = sp::PARADO, col = static_cast<int>(anim_ * 7) % 6;
    if (fallen) { row = sp::QUEDA; col = 3; }
    else if (save_ > 0 || diving_) { row = sp::PULO; col = 1; }
    else if (walked_ > 0) { row = sp::ANDAR; col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8); }
    sp::shadow(pos.x, 16);
    sp::draw(sp::craque(tall_ ? roster::dida() : roster::goleiro()), row, col,
             {pos.x, pos.y - (save_ > 0 ? std::sin(save_ / 0.45f * PI) * 12.0f : 0.0f)}, -1, flash > 0);
    if (fallen) dizzy({pos.x + 24.0f, pos.y - 34}, anim_);
}
