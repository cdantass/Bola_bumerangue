#include "Enemy.h"
#include <algorithm>
#include <cmath>
#include "Sprites.h"
#include "rlgl.h"

float approachZ(float z, float alvo, float passo) {
    return std::clamp(z + std::clamp(alvo - z, -passo, passo), cfg::Z_MIN, cfg::Z_MAX);
}

HitResult Actor::takeHit(int dmg, unsigned attackId, float dirX) {
    if (!alive() || std::find(recent_.begin(), recent_.end(), attackId) != recent_.end())
        return HitResult::Ignored;
    recent_[next_++ % recent_.size()] = attackId;
    if (!canBeDamaged(dirX)) return HitResult::Blocked;
    hp = std::max(0, hp - dmg);
    flash = cfg::FLASH_TIME;
    onDamaged(dirX);
    return HitResult::Damaged;
}

Enemy::Enemy(EnemyType type, float x, int athlete, float speed, std::string rua)
    : type_(type), rua_(std::move(rua)), athlete_(athlete), speed_(speed), anchor_(x) {
    pos.x = x;
    switch (type) {
    case EnemyType::Zagueiro: maxHp = hp = cfg::DEFENDER_HP; break;
    case EnemyType::Gandula:  maxHp = hp = cfg::THROWER_HP; break;
    case EnemyType::Mascote:  maxHp = hp = cfg::MASCOT_HP; width = 24; height = 38; break;
    case EnemyType::Capoeira: maxHp = hp = cfg::CAPOEIRA_HP; break;
    case EnemyType::Embaixador: maxHp = hp = cfg::JUGGLER_HP; timer_ = 1.2f; break;
    case EnemyType::Skatista: maxHp = hp = cfg::SKATER_HP; break;
    case EnemyType::Surfista: maxHp = hp = cfg::SURFER_HP; board_ = cfg::SURFER_BOARD; break;
    }
}

void Enemy::onDamaged(float dirX) {
    knock_ = 0.18f;
    knockDir_ = dirX >= 0 ? 1.0f : -1.0f;
}

void Enemy::stun(float dirX) {
    if (stunned()) return;
    stun_ = cfg::STUN_TIME;
    flash = cfg::FLASH_TIME;
    knockDir_ = dirX >= 0 ? 1.0f : -1.0f;
    knock_ = 0.15f;
    mode_ = Mode::Patrol;
    timer_ = 0.6f;
    vx_ = 0;
}

bool Enemy::consumeThrow(Shot& out) {
    if (!throwReady_) return false;
    throwReady_ = false;
    out = pending_;
    return true;
}

void Enemy::update(float dt, Vector2 playerPos, float playerZ, float camX) {
    const float before = pos.x, beforeZ = z;
    think(dt, playerPos, playerZ, camX);
    walked_ += std::hypot(pos.x - before, z - beforeZ);
    threw_ = std::max(0.0f, threw_ - dt);
    open_ = std::max(0.0f, open_ - dt);
}

void Enemy::think(float dt, Vector2 playerPos, float playerZ, float camX) {
    flash = std::max(0.0f, flash - dt);
    anim_ += dt * 10.0f;

    // Gravidade (mascote no ar, inclusive se for derrubado).
    if (pos.y < cfg::GROUND_Y || vy_ < 0) {
        vy_ += 800.0f * dt;
        pos.y = std::min(cfg::GROUND_Y, pos.y + vy_ * dt);
        if (pos.y >= cfg::GROUND_Y) { vy_ = 0; vx_ = 0; }
    }

    const float minX = camX + 10, maxX = camX + cfg::LOGICAL_W - 10;
    if (knock_ > 0) {
        knock_ -= dt;
        pos.x = std::min(pos.x + knockDir_ * 90.0f * dt, std::max(pos.x, maxX));
        return;
    }
    if (stun_ > 0) { stun_ -= dt; return; }
    if (calm_ > 0) { // disfarçando enquanto a ronda passa
        calm_ -= dt;
        mode_ = Mode::Patrol;
        timer_ = 0.9f;
        return;
    }

    // Entrando na tela.
    if (pos.x > maxX) { dir_ = -1; pos.x -= 70.0f * dt; anchor_ = maxX - 50; return; }
    if (pos.x < minX) { dir_ = 1;  pos.x += 70.0f * dt; anchor_ = minX + 50; return; }

    const float dx = playerPos.x - pos.x;
    switch (type_) {
    case EnemyType::Zagueiro: // fecha a linha do craque, mas devagar: dá para escapar de lado
        z = approachZ(z, playerZ, (mode_ == Mode::Charge ? 34.0f * speed_ : 14.0f) * dt);
        updateZagueiro(dt, dx, minX, maxX);
        break;
    case EnemyType::Gandula:  updateGandula(dt, playerPos, playerZ, minX, maxX); break;
    case EnemyType::Mascote:
        z = approachZ(z, playerZ, 26.0f * dt);
        updateMascote(dt, dx);
        break;
    case EnemyType::Capoeira:
        z = approachZ(z, playerZ, (mode_ == Mode::Patrol ? 24.0f : 6.0f) * speed_ * dt);
        updateCapoeira(dt, dx);
        break;
    case EnemyType::Embaixador: updateEmbaixador(dt, dx, playerZ, minX, maxX); break;
    case EnemyType::Skatista:   updateSkatista(dt, dx, playerZ, minX, maxX); break;
    case EnemyType::Surfista:
        z = approachZ(z, playerZ, (mode_ == Mode::Patrol ? 13.0f : 5.0f) * dt);
        updateSurfista(dt, dx);
        break;
    }
    pos.x = std::clamp(pos.x, minX, maxX);
}

void Enemy::updateZagueiro(float dt, float dx, float minX, float maxX) {
    switch (mode_) {
    case Mode::Patrol:
        pos.x += dir_ * 32.0f * dt;
        if (pos.x > anchor_ + 40) dir_ = -1;
        if (pos.x < anchor_ - 40) dir_ = 1;
        timer_ += dt;
        if (std::fabs(dx) < 150 || timer_ > 2.0f) { mode_ = Mode::Alert; timer_ = 0.35f; }
        break;
    case Mode::Alert: // pequeno aviso antes de avançar
        dir_ = dx >= 0 ? 1 : -1;
        timer_ -= dt;
        if (timer_ <= 0) { mode_ = Mode::Charge; timer_ = 1.8f; }
        break;
    case Mode::Charge:
        pos.x += dir_ * 78.0f * speed_ * dt;
        timer_ -= dt;
        // Continua reto por um tempo e só depois vira: dá para pular por cima.
        if (timer_ <= 0 || pos.x <= minX + 1 || pos.x >= maxX - 1) { mode_ = Mode::Alert; timer_ = 0.45f; }
        break;
    }
}

// Mantém distância, avisa e arremessa cone ou garrafa em arco.
void Enemy::updateGandula(float dt, Vector2 playerPos, float playerZ, float minX, float maxX) {
    const float dx = playerPos.x - pos.x;
    dir_ = dx >= 0 ? 1 : -1;
    timer_ -= dt;
    if (mode_ == Mode::Alert) {
        if (timer_ > 0) return;
        const float flight = 0.85f, gravity = 500.0f;
        const Vector2 from{pos.x, pos.y - 52};
        pending_ = Shot{from, {(playerPos.x - from.x) / flight,
                              (cfg::GROUND_Y - Shot::RADIUS - from.y - 0.5f * gravity * flight * flight) / flight}};
        pending_.lob = true;
        pending_.z = z;
        pending_.targetZ = playerZ;
        pending_.vz = (playerZ - z) / flight;
        pending_.targetX = playerPos.x;
        pending_.kind = rua_.rfind("rio_praia", 0) == 0 ? ShotKind::Coco : GetRandomValue(0, 1) ? ShotKind::Cone : ShotKind::Garrafa;
        throwReady_ = true;
        threw_ = 0.3f;
        mode_ = Mode::Patrol;
        timer_ = 1.8f;
        return;
    }
    if (std::fabs(dx) < 110 && pos.x > minX + 5 && pos.x < maxX - 5) pos.x -= dir_ * 40.0f * dt;
    else if (std::fabs(dx) > 210) pos.x += dir_ * 40.0f * dt;
    if (timer_ <= 0) { mode_ = Mode::Alert; timer_ = cfg::THROW_TELEGRAPH; }
}

// Pulos irregulares na direção do jogador.
void Enemy::updateMascote(float dt, float dx) {
    dir_ = dx >= 0 ? 1 : -1;
    if (pos.y < cfg::GROUND_Y || vy_ < 0) { pos.x += vx_ * dt; return; }
    timer_ -= dt;
    if (timer_ > 0) return;
    vy_ = -static_cast<float>(GetRandomValue(200, 350));
    vx_ = dir_ * speed_ * static_cast<float>(GetRandomValue(40, 130));
    if (GetRandomValue(0, 4) == 0) vx_ = -vx_ * 0.6f; // às vezes erra o lado
    timer_ = GetRandomValue(20, 60) / 100.0f;
    pos.y -= 0.1f;
}

// Ginga de longe, chega de aú e, perto, avisa e solta a meia-lua.
void Enemy::updateCapoeira(float dt, float dx) {
    const float dist = std::fabs(dx);
    timer_ -= dt;
    switch (mode_) {
    case Mode::Patrol:
        dir_ = dx >= 0 ? 1 : -1;
        wheel_ = dist > (wheel_ ? 100.0f : 165.0f);
        if (wheel_) pos.x += dir_ * 92.0f * speed_ * dt;
        else if (dist > 48) pos.x += dir_ * (18.0f + std::sin(anim_ * 0.45f) * 34.0f) * speed_ * dt;
        if (!wheel_ && dist < 78 && timer_ <= 0) { mode_ = Mode::Alert; timer_ = 0.42f; }
        break;
    case Mode::Alert:
        if (timer_ <= 0) { mode_ = Mode::Charge; timer_ = 0.5f; }
        break;
    case Mode::Charge:
        pos.x += dir_ * 70.0f * dt;
        if (timer_ <= 0) { mode_ = Mode::Patrol; timer_ = 1.3f; }
        break;
    }
}

// Embaixadinha de longe, entra na linha do craque e solta um chute reto: desvie, pule ou rebata.
void Enemy::updateEmbaixador(float dt, float dx, float playerZ, float minX, float maxX) {
    const float dist = std::fabs(dx);
    dir_ = dx >= 0 ? 1 : -1;
    timer_ -= dt;
    if (mode_ == Mode::Alert) { // linha travada: dá tempo de sair
        if (timer_ > 0) return;
        pending_ = Shot{{pos.x + dir_ * 16.0f, cfg::GROUND_Y - 13}, {dir_ * cfg::JUGGLER_SHOT * speed_, 0}};
        pending_.flat = true;
        pending_.z = z;
        throwReady_ = true;
        threw_ = 0.3f;
        mode_ = Mode::Patrol;
        timer_ = 1.7f;
        return;
    }
    z = approachZ(z, playerZ, 30.0f * dt);
    if (dist < 130 && pos.x > minX + 6 && pos.x < maxX - 6) pos.x -= dir_ * 34.0f * dt;
    else if (dist > 250) pos.x += dir_ * 44.0f * dt;
    if (timer_ <= 0 && std::fabs(z - playerZ) < 10) { mode_ = Mode::Alert; timer_ = 0.5f; }
}

// Desce embalado de ponta a ponta da tela; freia na borda, escolhe outra linha e volta.
void Enemy::updateSkatista(float dt, float dx, float playerZ, float minX, float maxX) {
    timer_ -= dt;
    switch (mode_) {
    case Mode::Patrol:
        dir_ = dx >= 0 ? 1 : -1;
        z = approachZ(z, playerZ, 46.0f * dt);
        if (timer_ <= 0) { mode_ = Mode::Alert; timer_ = 0.45f; }
        break;
    case Mode::Alert:
        if (timer_ <= 0) { mode_ = Mode::Charge; rolled_ = true; }
        break;
    case Mode::Charge:
        pos.x += dir_ * cfg::SKATER_SPEED * speed_ * dt;
        if ((dir_ < 0 && pos.x <= minX + 2) || (dir_ > 0 && pos.x >= maxX - 2)) { mode_ = Mode::Patrol; timer_ = GetRandomValue(70, 150) / 100.0f; }
        break;
    }
}

// Avança atrás da prancha e dá um empurrão de perto. Demora para virar: dá para pegar pelas costas.
void Enemy::updateSurfista(float dt, float dx) {
    const float dist = std::fabs(dx);
    timer_ -= dt;
    const int want = dx >= 0 ? 1 : -1;
    switch (mode_) {
    case Mode::Patrol:
        if (want != dir_) { if ((open_ += 2 * dt) > cfg::SURFER_TURN) { dir_ = want; open_ = 0; } break; } // open_ desce sozinho
        open_ = 0;
        if (dist > 60) pos.x += dir_ * 36.0f * speed_ * dt;
        if (dist < 105 && timer_ <= 0) { mode_ = Mode::Alert; timer_ = 0.45f; }
        break;
    case Mode::Alert:
        if (timer_ <= 0) { mode_ = Mode::Charge; timer_ = 0.55f; }
        break;
    case Mode::Charge:
        pos.x += dir_ * 150.0f * speed_ * dt;
        if (timer_ <= 0) { mode_ = Mode::Patrol; timer_ = 1.5f; }
        break;
    }
}

Rectangle Enemy::bounds() const {
    Rectangle r = Actor::bounds();
    if (type_ == EnemyType::Capoeira && mode_ == Mode::Charge && alive()) { // a perna alcança longe
        r.width += 20;
        if (dir_ < 0) r.x -= 20;
    }
    return r;
}

void Enemy::drawCapoeira() const {
    namespace sp = sprites;
    const Texture2D t = sp::rua(rua_.empty() ? "capoeira1" : rua_);
    int row = sp::R_GINGA, col = static_cast<int>(anim_ * 0.7f) % 8;
    if (stunned()) { row = sp::R_QUEDA; col = std::min(3, static_cast<int>((cfg::STUN_TIME - stun_) * 14)); }
    else if (knock_ > 0) { row = sp::R_DOR; col = knock_ > 0.09f ? 0 : 1; }
    else if (threw_ > 0) { row = sp::R_MEIALUA; col = std::min(7, static_cast<int>((0.4f - threw_) * 20)); }
    else if (mode_ == Mode::Alert) { row = sp::R_MEIALUA; col = 0; }
    else if (mode_ == Mode::Charge) { row = sp::R_MEIALUA; col = std::min(7, static_cast<int>((0.5f - timer_) * 16)); }
    else if (wheel_) { row = sp::R_AU; col = static_cast<int>(walked_ / 13) % 8; }
    sp::draw(t, row, col, pos, dir_, flash > 0);
    if (canReturn() && mode_ == Mode::Patrol)       // guarda fechada: vai devolver o chute normal
        for (int i = 0; i < 3; ++i) {
            const float a = anim_ * 0.5f + i * 2.09f;
            DrawCircleV({pos.x + std::cos(a) * 9, pos.y - sp::ALTURA + 2 + std::sin(a) * 2}, 2, SKYBLUE);
        }
}

// Embaixador, skatista e surfista: corpo da folha da rua mais bola, skate ou prancha.
void Enemy::drawRio() const {
    namespace sp = sprites;
    const Texture2D t = sp::rua(rua_);
    const bool down = stunned(), hurtNow = knock_ > 0;
    int row = sp::R_PARADO, col = static_cast<int>(anim_ * 0.7f) % 6;
    if (down) { row = sp::R_QUEDA; col = std::min(3, static_cast<int>((cfg::STUN_TIME - stun_) * 14)); }
    else if (hurtNow) { row = sp::R_DOR; col = knock_ > 0.09f ? 0 : 1; }
    else if (threw_ > 0) { row = sp::R_CHUTE; col = 5 - std::min(3, static_cast<int>(threw_ * 13)); }
    else if (calm_ > 0 && type_ != EnemyType::Skatista) {}
    else if (type_ == EnemyType::Embaixador && mode_ == Mode::Alert) { row = sp::R_CHUTE; col = 0; }
    else if (type_ == EnemyType::Embaixador) { row = sp::R_ESPECIAL; col = static_cast<int>(anim_ * 0.9f) % 8; }
    else if (type_ == EnemyType::Skatista) { row = sp::R_ESPECIAL; col = mode_ == Mode::Charge ? static_cast<int>(anim_) % 4 : 0; }
    else if (type_ == EnemyType::Surfista && mode_ == Mode::Charge) { row = sp::R_CORRIDA; col = sp::quadroPasso(walked_, sp::PASSO_CORRIDA, 10); }
    else if (type_ == EnemyType::Surfista && mode_ == Mode::Patrol && open_ <= 0) { row = sp::R_ANDAR; col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8); }
    sp::draw(t, row, col, pos, dir_, flash > 0);

    if (type_ == EnemyType::Embaixador && !down && !hurtNow && threw_ <= 0) { // a bola sobe a cada toque do pé
        const float hop = std::fabs(std::sin(anim_ * 0.35f));
        sp::ball(mode_ == Mode::Alert ? Vector2{pos.x + dir_ * 14.0f, pos.y - 7} : Vector2{pos.x + dir_ * 17.0f, pos.y - 20 - hop * 30}, anim_ * 0.4f);
    }
    if (type_ == EnemyType::Surfista && board_ > 0 && !down) {
        const float push = mode_ == Mode::Charge ? 5.0f : mode_ == Mode::Alert ? -4.0f : 0.0f;
        sp::draw(sp::rua("rio_itens"), 0, athlete_ % 4, {pos.x + dir_ * push, pos.y}, dir_, flash > 0);
    }
}

void Enemy::drawMascote(bool white) const {
    const Color fur = white ? WHITE : Color{250, 140, 30, 255};
    const float x = pos.x, y = pos.y;
    const float squash = (y >= cfg::GROUND_Y && timer_ < 0.2f) ? 4.0f : 0.0f;
    DrawRectangleRec({x - 8, y - 5, 6, 5}, white ? WHITE : DARKGREEN);
    DrawRectangleRec({x + 2, y - 5, 6, 5}, white ? WHITE : DARKGREEN);
    DrawEllipse(static_cast<int>(x), static_cast<int>(y - 13 + squash / 2), 11 + squash / 2, 10 - squash / 2, fur);
    DrawCircleV({x - 7, y - 24 + squash}, 4, fur);
    DrawCircleV({x + 7, y - 24 + squash}, 4, fur);
    DrawCircleV({x - 3, y - 16 + squash}, 3, WHITE);
    DrawCircleV({x + 4, y - 16 + squash}, 4, WHITE);
    DrawRectangleRec({x - 3 + dir_, y - 17 + squash, 2, 2}, BLACK);
    DrawRectangleRec({x + 4 + dir_, y - 18 + squash, 2, 2}, BLACK);
    DrawRectangleRec({x - 5, y - 10 + squash, 11, 3}, MAROON);
}

// Zagueiro ou gandula em sprite: roupa do lugar ou uniforme do elenco.
void Enemy::drawPerson() const {
    namespace sp = sprites;
    const bool street = !rua_.empty();
    const Look& l = type_ == EnemyType::Gandula ? roster::ballBoy() : roster::defenders()[athlete_ % roster::defenders().size()];
    const Texture2D t = street ? sp::rua(rua_) : sp::craque(l);
    const bool patrol = mode_ == Mode::Patrol;
    int row = street ? sp::R_PARADO : sp::PARADO, col = static_cast<int>(anim_ * 0.7f) % 6;
    if (stunned()) { row = street ? sp::R_QUEDA : sp::QUEDA; col = std::min(3, static_cast<int>((cfg::STUN_TIME - stun_) * 14)); }
    else if (knock_ > 0) { row = street ? sp::R_DOR : sp::DOR; col = knock_ > 0.09f ? 0 : 1; }
    else if (threw_ > 0) { row = street ? sp::R_CHUTE : sp::CHUTE; col = 5 - std::min(3, static_cast<int>(threw_ * 13)); }
    else if (type_ == EnemyType::Zagueiro && mode_ == Mode::Charge) { row = street ? sp::R_CORRIDA : sp::CORRIDA; col = sp::quadroPasso(walked_, sp::PASSO_CORRIDA, 10); }
    else if (patrol && walked_ > 0) { row = street ? sp::R_ANDAR : sp::ANDAR; col = sp::quadroPasso(walked_, sp::PASSO_ANDAR, 8); }
    sp::draw(t, row, col, pos, dir_, flash > 0);

    if (type_ == EnemyType::Gandula && mode_ == Mode::Alert) // objeto erguido = vai arremessar
        DrawCircleV({pos.x - dir_ * 12.0f, pos.y - sp::ALTURA - 2}, 5, static_cast<int>(timer_ * 16) % 2 ? ORANGE : RED);
    if (type_ == EnemyType::Zagueiro && !street && !stunned()) sp::text(l.name.c_str(), pos.x, pos.y - sp::ALTURA - 18, 10, WHITE);
}

void Enemy::draw() const {
    const float x = pos.x, y = pos.y;
    const bool mascot = type_ == EnemyType::Mascote;
    const float top = y - (mascot ? 50.0f : sprites::ALTURA);

    sprites::shadow(x);
    if (type_ == EnemyType::Capoeira) drawCapoeira();
    else if (type_ == EnemyType::Embaixador || type_ == EnemyType::Skatista || type_ == EnemyType::Surfista) drawRio();
    else if (!mascot) drawPerson();
    else {      // mesmo mascote de antes, ampliado para a escala dos sprites
        rlPushMatrix();
        rlTranslatef(x, cfg::GROUND_Y, 0);
        if (stunned()) rlRotatef(90.0f * dir_, 0, 0, 1);
        rlScalef(1.65f, 1.65f, 1);
        rlTranslatef(-x, -cfg::GROUND_Y - (stunned() ? 9.0f : 0.0f), 0);
        drawMascote(flash > 0);
        rlPopMatrix();
    }
    if (stunned())
        for (int i = 0; i < 3; ++i) {
            const float ang = anim_ * 0.6f + i * 2.09f;
            DrawCircleV({x - dir_ * 22.0f + std::cos(ang) * 11, y - 34 + std::sin(ang) * 3}, 2, YELLOW);
        }
    else if (calm_ > 0) sprites::text("fiu", x, top - 22, 10, SKYBLUE);
    else if (mode_ == Mode::Alert) sprites::text("!", x, top - 32, 20, YELLOW);
    if (hp < maxHp) {
        DrawRectangleRec({x - 12, top - 7, 24, 4}, BLACK);
        DrawRectangleRec({x - 11, top - 6, 22.0f * hp / maxHp, 2}, RED);
    }
}
