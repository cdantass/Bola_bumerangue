#include "Game.h"
#include <algorithm>
#include <cmath>
#include "Backdrop.h"

namespace {
bool sameLine(float a, float b, float reach = cfg::HIT_DEPTH) { return std::fabs(a - b) < reach; }
}

Game::Game() {
    creator_.load();
    progress_.load();
    if (creator_.exists()) pick_ = pickCount() - 1;
    player_.setLook(pickLook(creator_.exists() ? pick_ : 0));
    startStage(0, 0, cfg::PLAYER_START_LIVES);
    screen_ = Screen::Title;
}

Look Game::pickLook(int i) const {
    return i + 1 < pickCount() ? roster::stars()[i] : creator_.look();
}

void Game::openCreator() {
    creator_.open();
    pickTime_ = 0;
    screen_ = Screen::Create;
}

void Game::confirmPick() {
    if (customPicked() && !creator_.exists()) { openCreator(); return; }
    player_.setLook(pickLook(pick_));
    screen_ = Screen::Map;
    play(Sfx::Confirma);
}

void Game::navigate(const MenuInput& in) {
    if (screen_ == Screen::Select) {
        if (in.dx) { pick_ = (pick_ + in.dx + pickCount()) % pickCount(); pickTime_ = 0; play(Sfx::Menu); }
        if (in.edit && customPicked()) openCreator();
        else if (in.back) screen_ = Screen::Title;
        else if (in.confirm) confirmPick();
    } else if (screen_ == Screen::Create) {
        if (in.dy) { creator_.move(in.dy); pickTime_ = 0; }
        if (in.dx) { creator_.change(in.dx); pickTime_ = 0; play(Sfx::Menu); }
        if (in.letter) creator_.type(in.letter);
        if (in.erase) creator_.erase();
        if (in.random && !creator_.typing()) { creator_.randomize(); play(Sfx::Confirma); }
        if (in.confirm) { creator_.save(); play(Sfx::Vitoria); }
        else if (in.back) creator_.cancel();
        if (in.confirm || in.back) { screen_ = Screen::Select; pickTime_ = 0; }
    } else if (screen_ == Screen::Map) {
        const int n = static_cast<int>(cities().size()), d = in.dx ? in.dx : in.dy;
        if (d) { city_ = (city_ + d + n) % n; play(Sfx::Menu); }
        if (in.back) { screen_ = Screen::Select; pickTime_ = 0; }
        else if (in.confirm && cities()[city_].open()) { newGame(); play(Sfx::Apito); }
        else if (in.confirm) play(Sfx::Bloqueio);
    } else if ((screen_ == Screen::Paused || screen_ == Screen::GameOver) && in.erase) {
        screen_ = Screen::Map;
    } else if (screen_ == Screen::Title && in.confirm) {
        screen_ = Screen::Select;
        pickTime_ = 0;
        play(Sfx::Confirma);
    }
}

// Rua e praia: adversários aleatórios com a roupa do lugar.
std::string Game::rioKit(const char* place, int looks, std::vector<int>& bag) {
    if (bag.empty())
        for (int k = 1; k <= looks; ++k) bag.insert(bag.begin() + GetRandomValue(0, static_cast<int>(bag.size())), k);
    const int k = bag.back();
    bag.pop_back();
    return TextFormat("rio_%s%d", place, k);
}

std::string Game::localKit(Scenery s, EnemyType type, int i) {
    if (stage().backdrop == Backdrop::RIO) { // cada adversário aparece uma vez só na fase
        if (type == EnemyType::Skatista) return rioKit("ladeira", 5, hillBag_); // folhas com a pose no skate...
        if (type == EnemyType::Embaixador) return rioKit("quadra", 6, courtBag_); // ...e com a embaixadinha
        if (s == Scenery::ORLA) return rioKit("praia", 14, beachBag_);
        return stage().arenas[camera_.arena()].camX > 700 ? rioKit("ladeira", 5, hillBag_) : rioKit("quadra", 6, courtBag_);
    }
    static const char* const PELO[] = {"pelo1", "pelo2", "pelo3", "pelo4"};
    if (stage().backdrop == Backdrop::PELOURINHO) return PELO[(i + GetRandomValue(0, 1) * 2) % 4];
    static const char* const STREET[] = {"quadra1", "quadra2", "ladeira1", "ladeira2"};
    static const char* const BEACH[] = {"praia1", "praia2", "praia3"};
    if (s == Scenery::VARZEA || s == Scenery::FAVELA) return STREET[(i + GetRandomValue(0, 1) * 2) % 4];
    if (s == Scenery::ORLA) return BEACH[(i + GetRandomValue(0, 2)) % 3];
    return "";
}

void Game::newGame() {
    combo_ = {};
    hitsTaken_ = 0;
    if (!cities()[city_].open()) city_ = 0;
    startStage(cities()[city_].firstStage, 0, cfg::PLAYER_START_LIVES);
}

void Game::startStage(int stage, int arena, int lives) {
    stage_ = stage;
    for (int i = 0; i < static_cast<int>(cities().size()); ++i) // a fase diz em que cidade estamos
        if (cities()[i].open() && stage >= cities()[i].firstStage && stage <= cities()[i].lastStage) city_ = i;
    camera_.reset(this->stage(), arena);
    player_.reset(camera_.x() + (arena == 0 ? this->stage().startX : 60.0f));
    player_.setLives(lives);
    ball_.reset(player_);
    enemies_.clear();
    mini_.reset();
    boss_.reset();
    keeper_.reset();
    cage_ = {};
    tech_ = {};
    powers_.clear();
    crates_.clear();
    extras_.clear();
    hazards_.clear();
    sounds_.clear();
    fx_.clear();
    combo_.count = 0;
    tripleTime_ = hype_ = 0;
    bossDown_ = leaving_ = charging_ = false;
    charge_ = arrival_ = 0;
    charms_ = this->stage().charms;
    charmsFound_ = 0;
    kids_.clear();
    for (const Family& f : this->stage().families) kids_.emplace_back(f);
    patrol_ = {};
    patrol_.timer = cfg::PATROL_FIRST;
    courtBag_.clear();
    hillBag_.clear();
    beachBag_.clear();
    // No Brasil o craque joga descalço e só calça a chuteira no Maracanã.
    const Scenery first = this->stage().arenas.front().scenery;
    player_.setBarefoot(this->stage().region == Region::BRASIL && first != Scenery::ESTADIO_GRANDE);
    input_ = {};
    hitstop_ = victoryDelay_ = 0;
    screen_ = Screen::Playing;
    intro_ = arena == 0 ? 2.5f : 0.0f;
    spawnArena(arena);
}

void Game::spawnArena(int arena) {
    const ArenaDef& def = stage().arenas[arena];
    const float cx = def.camX;
    int athlete = stage_ + arena;
    enemies_.clear();
    mini_.reset();
    if (!guarded(def.boss)) { boss_.reset(); keeper_.reset(); }
    cage_ = {};
    for (const auto& s : def.spawns) {
        enemies_.emplace_back(s.type, cx + s.offset, athlete, s.speed,
                              s.type == EnemyType::Capoeira ? "capoeira" + std::to_string(1 + athlete % 3) : s.type == EnemyType::Mascote ? "" : localKit(def.scenery, s.type, athlete));
        enemies_.back().z = static_cast<float>(GetRandomValue(def.scenery == Scenery::ORLA ? 0 : -20, 24)); // espalhados; na praia, longe da areia
        ++athlete;
    }
    for (const auto& c : def.crates) crates_.push_back({cx + c.offset, arena % 2 ? -14.0f : 14.0f, c.drop, true});
    if (def.cageOffset >= 0) {
        cage_ = {cx + def.cageOffset, true, false};
        tech_ = {};
        tech_.pos = {cage_.x, cfg::GROUND_Y};
    }
    if (def.miniBoss == BossKind::RAMOS) mini_ = std::make_unique<MiniBoss>(cx + 510);
    if (def.boss == BossKind::RAMOS) mini_ = std::make_unique<MiniBoss>(cx + 510, 14);
    else if (def.boss != BossKind::NENHUM && !guarded(def.boss)) boss_ = std::make_unique<Boss>(cx + 500, def.boss);
    // O goleiro e o zagueiro já esperam no lugar quando a câmera chega.
    for (int a = arena; a <= arena + 1 && a < static_cast<int>(stage().arenas.size()); ++a) {
        const ArenaDef& last = stage().arenas[a];
        if (!guarded(last.boss) || keeper_) continue;
        boss_ = std::make_unique<Boss>(last.camX + 340, last.boss);
        keeper_ = std::make_unique<Keeper>(last.camX + cfg::GOAL_X, last.boss);
    }
    if (def.boss != BossKind::NENHUM) {
        fx_.banner(TextFormat("%s!", guarded(def.boss) ? keeper_->name() : bossName(def.boss)), YELLOW, 1.6f);
        play(Sfx::Torcida);
    }
}

bool Game::arenaClear() const {
    const bool commons = std::none_of(enemies_.begin(), enemies_.end(),
                                      [](const Enemy& e) { return e.alive(); });
    return commons && !(mini_ && mini_->alive()) && !(guarded(bossHere()) ? duel() : fighting());
}

void Game::feedInput(const Input& in) {
    input_.left = in.left;
    input_.right = in.right;
    input_.up = in.up;
    input_.down = in.down;
    input_.kickHeld = in.kickHeld;
    input_.jumpHeld = in.jumpHeld;
    input_.recallHeld = in.recallHeld;
    input_.jump = input_.jump || in.jump;
    input_.kick = input_.kick || in.kick;
    input_.recall = input_.recall || in.recall;
    input_.slide = input_.slide || in.slide;
}

void Game::menu(bool confirm, bool restart, bool pause, bool skipArena, bool skipStage) {
    const int stages = static_cast<int>(campaign().size());
    switch (screen_) {
    case Screen::Title:
    case Screen::Select:
    case Screen::Create:
    case Screen::Map: break; // ver navigate()
    case Screen::Travel:
        if (confirm || pause) { // pula a viagem
            travel_ = backdrop::TRAVEL_TIME;
            ride_.skip();
        }
        break;
    case Screen::Playing:
        if (pause) screen_ = Screen::Paused;
        else if (restart) newGame();
        else if (skipStage && stage_ + 1 < stages) startStage(stage_ + 1, 0, player_.lives());
        else if (skipArena && !camera_.lastArena()) startStage(stage_, camera_.arena() + 1, player_.lives());
        break;
    case Screen::Paused:
        if (pause || confirm) { screen_ = Screen::Playing; input_ = {}; }
        else if (restart) newGame();
        break;
    case Screen::GameOver:
        if (confirm) startStage(stage_, camera_.arena(), cfg::PLAYER_START_LIVES);
        else if (restart) newGame();
        break;
    case Screen::StageClear:
        if (cityFinal()) {
            if (confirm) screen_ = Screen::Map;
            else if (restart) newGame();
        } else if (confirm) startStage(stage_ + 1, 0, player_.lives() + 1);
        break;
    case Screen::Victory:
        if (confirm || restart) newGame();
        break;
    }
}

void Game::applySurfaces() {
    const Physics& ph = stage().physics;
    float traction = ph.playerTraction, friction = ph.ballFriction, bounce = ph.ballBounce;
    bool bump = false;
    for (const auto& z : stage().zones) {
        auto inside = [&](float x) { return x >= z.x && x <= z.x + z.width; };
        if (inside(player_.position().x) && z.type == ZoneType::GELO) traction = 0.3f;
        if (!inside(ball_.position().x)) continue;
        if (z.type == ZoneType::GELO) friction = 0.2f;
        else if (z.type == ZoneType::POCA) { friction = 3.5f; bounce = 0.35f; }
        else bump = true;
    }
    player_.setTraction(traction);
    ball_.setSurface(friction, bounce, bump);
}

void Game::play(Sfx s) {
    if (std::find(sounds_.begin(), sounds_.end(), s) == sounds_.end()) sounds_.push_back(s);
}

void Game::impact(float shake) {
    hitstop_ = cfg::HITSTOP;
    this->shake(shake);
}

void Game::addCombo(int points) {
    ++combo_.count;
    combo_.best = std::max(combo_.best, combo_.count);
    combo_.timer = cfg::COMBO_WINDOW;
    combo_.score += points * combo_.multiplier();
}

void Game::arriveAtStadium() {
    const bool moto = stage().backdrop == Backdrop::PELOURINHO;
    startStage(stage_ + 1, 0, player_.lives());
    arrival_ = moto ? 2.4f : 1.2f;
    play(Sfx::Torcida);
    if (!moto) return;
    combo_.score += ride_.ribbons() * 50;
    if (ride_.lifeBonus()) {
        player_.heal();
        fx_.text({player_.position().x, player_.position().y - 92}, "+1 VIDA", LIME, 20);
    }
}

// Fitinhas escondidas no tour: achar todas realiza o pedido.
void Game::updateCharms() {
    const Rectangle body = player_.bounds();
    for (std::size_t i = 0; i < charms_.size(); ++i) {
        const Charm c = charms_[i];
        if (!sameLine(c.z, player_.z(), 13) || !CheckCollisionCircleRec({c.x, cfg::GROUND_Y - 18 - c.height}, 11, body)) continue;
        charms_.erase(charms_.begin() + static_cast<std::ptrdiff_t>(i));
        ++charmsFound_;
        combo_.score += 200;
        at(c.x, c.z);
        fx_.stars({c.x, cfg::GROUND_Y - 30 - c.height});
        play(Sfx::Fitinha);
        const Vector2 above{player_.position().x, player_.position().y - 92};
        if (charms_.empty()) {
            player_.heal();
            ball_.ignite();
            play(Sfx::Vitoria);
            fx_.text(above, "PEDIDO REALIZADO!", YELLOW, 20);
        } else fx_.text(above, TextFormat("FITINHA %d/%d", charmsFound_, static_cast<int>(stage().charms.size())), SKYBLUE);
        return;
    }
}

// Batuque e berimbau tocam quando o craque chega perto dos músicos.
void Game::updateMusic(float dt) {
    if (stage().backdrop != Backdrop::PELOURINHO) return;
    const float x = player_.position().x;
    const bool drums = std::fabs(x - backdrop::BATUQUE_X) < 330, roda = std::fabs(x - backdrop::RODA_X) < 330;
    if (!drums && !roda) { beat_ = 0; beatTime_ = 0; return; }
    beatTime_ -= dt;
    if (beatTime_ > 0) return;
    beatTime_ += 0.15f;
    const int k = beat_++ % 16;
    if (drums) { // samba-reggae
        if (k == 0 || k == 8 || k == 11) play(Sfx::Surdo);
        if (k == 2 || k == 3 || k == 6 || k == 7 || k == 10 || k == 14 || k == 15) play(Sfx::Caixa);
    } else {     // toque de Angola: tchi-tchi dom dim
        const int q = k % 8;
        if (q == 0 || q == 1) play(Sfx::BerimbauChiado);
        else if (q == 2) play(Sfx::BerimbauGrave);
        else if (q == 4) play(Sfx::BerimbauAgudo);
    }
}

void Game::step(float dt) {
    if (screen_ == Screen::Travel) {
        if (stage().backdrop == Backdrop::PELOURINHO) {
            ride_.update(dt, input_, sounds_);
            if (ride_.done()) arriveAtStadium();
        } else if ((travel_ += dt) >= backdrop::TRAVEL_TIME) arriveAtStadium();
        input_.clearPressed();
        return;
    }
    if (screen_ == Screen::Victory) { fx_.update(dt); input_.clearPressed(); return; }
    if (screen_ != Screen::Playing) { input_.clearPressed(); return; }
    time_ += dt;
    if (hitstop_ > 0) { hitstop_ -= dt; return; } // mantém os botões no buffer
    updateWorld(dt);
    input_.clearPressed();
}

float Game::lift(float x, float z) const { return backdrop::terrain(stage().backdrop, x) + z; }

const Area* Game::area() const {
    const Area* here = nullptr;
    for (const auto& a : stage().areas)
        if (player_.position().x >= a.x) here = &a;
    return here;
}

const char* Game::areaName() const { return area() ? area()->name : stage().name; }

const char* Game::music() const {
    const bool inGame = screen_ == Screen::Playing || screen_ == Screen::Paused || screen_ == Screen::GameOver;
    return inGame && area() ? area()->music : nullptr;
}

const char* Game::ambience() const {
    const bool inGame = screen_ == Screen::Playing || screen_ == Screen::Paused || screen_ == Screen::GameOver || screen_ == Screen::StageClear;
    if (!inGame) return nullptr;
    return area() && area()->ambience ? area()->ambience : stage().ambience;
}

// Crianças da praia: chegou muito perto com a bola no pé, elas tomam e só largam depois de 4 segundos.
void Game::updateKids(float dt) {
    for (auto& k : kids_) {
        const bool can = ball_.state() == BallState::NO_PE && !player_.sliding() && !player_.celebrating();
        const Kid::Act act = k.update(dt, player_.position(), player_.z(), can, camera_.x());
        if (act == Kid::Act::Avisou) play(Sfx::Alerta);
        if (act == Kid::Act::Tomou) {
            charging_ = false;
            charge_ = 0;
            play(Sfx::Recruta);
            at(k.pos.x, k.z);
            fx_.text({k.pos.x, k.pos.y - 96}, "PEGUEI!", YELLOW, 20);
        }
        if (k.hasBall()) ball_.hold(k.ball(), k.z);
        else if (act == Kid::Act::Soltou) { ball_.hold(k.ball(), k.z); ball_.release(); play(Sfx::Quique); }
    }
}

// Quem assiste não é adversário: bolada ou carrinho neles chama a polícia.
void Game::updatePublic() {
    if (!area() || !area()->ambience || patrol_.called) return;
    const bool shot = ball_.state() == BallState::VOANDO && ball_.dangerous();
    if (!shot && !player_.sliding()) return;
    auto touched = [&](float x, float z) {
        const Rectangle body{x - 9, cfg::GROUND_Y - 56, 18, 56};
        if (shot && sameLine(ball_.z(), z, 20) && CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS, body)) {
            ball_.parry(ball_.velocity().x > 0 ? -1.0f : 1.0f);
            return true;
        }
        return player_.sliding() && sameLine(player_.z(), z, 20) && CheckCollisionRecs(player_.bounds(), body);
    };
    for (const Family& f : stage().families) if (touched(f.x, kids::HOME_Z)) { callPolice(f.x); return; }
    for (int i = 0; i < backdrop::strollers(); ++i) {
        const float x = backdrop::strollerX(i, clock_);
        if (touched(x, backdrop::STROLL_Z)) { callPolice(x); return; }
    }
}

void Game::callPolice(float x) {
    Patrol& p = patrol_;
    at(x, kids::HOME_Z);
    fx_.text({x, cfg::GROUND_Y - 92}, "EI!", RAYWHITE, 20);
    play(Sfx::Acerto);
    if (!p.on) {
        p.on = true;
        p.x = x > camera_.x() + cfg::LOGICAL_W / 2.0f ? camera_.x() + cfg::LOGICAL_W + 60 : camera_.x() - 60;
    }
    p.called = true;
    p.target = x + (p.x < x ? -52.0f : 52.0f);
    p.stop = 0;
}

// Ronda cruza o fundo de tempos em tempos (os adversários disfarçam). Chamada, vai até o local e dá a bronca.
void Game::updatePatrol(float dt) {
    if (!area() || !area()->ambience) return; // só na orla
    Patrol& p = patrol_;
    const float left = camera_.x() - 60, right = camera_.x() + cfg::LOGICAL_W + 60;
    if (!p.on) {
        if ((p.timer -= dt) > 0) return;
        p.on = true;
        p.noticed = false;
        p.dir = -p.dir;
        p.x = p.dir > 0 ? left : right;
    }
    if (p.stop > 0) {                       // parado, chamando a atenção
        if ((p.stop -= dt) <= 0) p.called = false;
    } else if (p.called) {
        p.dir = p.target > p.x ? 1 : -1;
        p.x += p.dir * std::min(210.0f * dt, std::fabs(p.target - p.x));
        if (std::fabs(p.target - p.x) < 1) {
            p.stop = cfg::PATROL_WARN;
            p.dir = player_.position().x >= p.x ? 1 : -1;
            ++p.warnings;
            play(Sfx::Apito);
            const Vector2 at0{std::clamp(p.x, camera_.x() + 110, camera_.x() + cfg::LOGICAL_W - 110), cfg::GROUND_Y - 96};
            at(p.x, -30);
            if (p.warnings == 1) fx_.text(at0, "CUIDADO COM O POVO!", RAYWHITE, 20);
            else {                          // reincidente
                fx_.text(at0, "CARTÃO AMARELO!", YELLOW, 20);
                fx_.text({at0.x, at0.y + 18}, TextFormat("-%d PONTOS", cfg::CARD_PENALTY), YELLOW);
                combo_.score = std::max(0, combo_.score - cfg::CARD_PENALTY);
                combo_.count = 0;
            }
        }
    } else p.x += p.dir * 66.0f * dt;
    for (auto& e : enemies_) {
        if (!e.alive() || std::fabs(e.pos.x - p.x) > cfg::PATROL_REACH || e.pos.x > camera_.x() + cfg::LOGICAL_W) continue;
        if (e.behave() && !p.noticed && !p.called) {
            p.noticed = true;
            at(e.pos.x, e.z);
            fx_.text({std::clamp(e.pos.x, camera_.x() + 60, camera_.x() + cfg::LOGICAL_W - 60), e.pos.y - 100}, "DISFARÇA!", SKYBLUE);
        }
    }
    if (!p.called && ((p.dir > 0 && p.x > right) || (p.dir < 0 && p.x < left))) { p.on = false; p.timer = cfg::PATROL_EVERY; }
}

// A prancha segura o chute de frente e quebra depois de três; BOMBA, bicicleta e fogo quebram de uma vez.
bool Game::hitBoard(Enemy& e, Vector2 from, float z, float dirX, bool strong) {
    if (!e.alive() || !e.shielded(dirX) || !sameLine(z, e.z) || !CheckCollisionCircleRec(from, cfg::BALL_RADIUS + 5, e.bounds())) return false;
    const bool broke = e.dentBoard(strong ? cfg::SURFER_BOARD : 1);
    at(e.pos.x, e.z);
    const Vector2 head{std::clamp(e.pos.x, camera_.x() + 100, camera_.x() + cfg::LOGICAL_W - 100), e.pos.y - 92};
    if (broke) {
        fx_.debris({e.pos.x, e.pos.y - 34}, SKYBLUE);
        fx_.text(head, "QUEBROU A PRANCHA!", YELLOW, 20);
        play(Sfx::Quebra);
        impact(3.0f);
        addCombo(20);
    } else {
        fx_.sparks({e.pos.x, e.pos.y - 34}, RAYWHITE, 6);
        fx_.text(head, "NA PRANCHA!", RAYWHITE);
        play(Sfx::Bloqueio);
    }
    return !strong; // o chute forte quebra e segue até o surfista
}

// Cima/baixo mandam na diagonal; sem apertar nada, ajuda leve em quem está quase na linha.
float Game::aimZ() const {
    if (input_.up != input_.down) return input_.up ? -cfg::BALL_AIM_Z : cfg::BALL_AIM_Z;
    float best = 260, aim = 0;
    auto look = [&](const Actor& a) {
        const float dx = (a.pos.x - player_.position().x) * player_.facing(), dz = a.z - player_.z();
        if (!a.alive() || dx < 10 || dx > best || std::fabs(dz) > 26) return;
        best = dx;
        aim = std::clamp(dz / (dx / cfg::BALL_KICK_SPEED), -70.0f, 70.0f);
    };
    for (const auto& e : enemies_) look(e);
    if (mini_) look(*mini_);
    if (fighting() && !guarded(bossHere())) look(*boss_); // contra o goleiro, a mira é toda do craque
    return aim;
}

// Toque rápido = chute normal ao soltar; segurar até encher = BOMBA; no alto do pulo = bicicleta.
void Game::updateKick(float dt) {
    if (ball_.state() != BallState::NO_PE || player_.celebrating()) { charging_ = false; charge_ = 0; }
    else if (input_.kick && !player_.onGround()) {
        const bool bicycle = player_.position().y < cfg::GROUND_Y - 40;
        kickBall(bicycle, bicycle);
    } else {
        if (input_.kick) charging_ = true;
        if (charging_ && input_.kickHeld) {
            const bool ready = charge_ >= cfg::CHARGE_TIME;
            charge_ += dt;
            if (!ready && charge_ >= cfg::CHARGE_TIME) play(Sfx::Item);
        } else if (charging_) kickBall(charge_ >= cfg::CHARGE_TIME, false);
    }
    player_.setCharge(charge_ > 0.12f ? charge() : 0.0f); // toque curto não mostra a barra
}

void Game::kickBall(bool power, bool bicycle) {
    charging_ = false;
    charge_ = 0;
    const float vz = aimZ();
    if (!ball_.kick(player_, vz, power)) return;
    player_.playKick(bicycle);
    play(power || ball_.onFire() ? Sfx::Bomba : Sfx::Chute);
    shake(ball_.onFire() || power ? 3.0f : 1.2f);
    const Vector2 foot = player_.foot();
    at(foot.x, player_.z());
    fx_.dust(foot, static_cast<float>(player_.facing()), power ? 10 : 5);
    if (power) fx_.text({player_.position().x, player_.position().y - 92}, bicycle ? "BICICLETA!" : "BOMBA!", YELLOW, 20);
    if (tripleTime_ > 0) { // duas bolas extras abrindo em leque
        const float vx = player_.facing() * cfg::BALL_KICK_SPEED;
        extras_.push_back({foot, {vx * 0.90f, -90.0f}, 1.2f, extraId_++, player_.z(), vz - 60});
        extras_.push_back({foot, {vx * 0.90f, -90.0f}, 1.2f, extraId_++, player_.z(), vz + 60});
    }
}

void Game::updateWorld(float dt) {
    const bool wasGrounded = player_.onGround(), wasSliding = player_.sliding();
    applySurfaces();
    intro_ = std::max(0.0f, intro_ - dt);
    arrival_ = std::max(0.0f, arrival_ - dt);
    player_.update(input_, dt, camera_.x());
    if (keeper_) player_.limitX(goalX(player_.z()) - 16);
    if (wasGrounded && !player_.onGround() && input_.jump) play(Sfx::Pulo);
    if (!wasSliding && player_.sliding()) play(Sfx::Carrinho);

    // Poeira e tufos de grama ao correr e dar carrinho.
    dustTimer_ -= dt;
    at(player_.position().x, player_.z());
    if (player_.onGround() && dustTimer_ <= 0 && (player_.sliding() || input_.left || input_.right)) {
        fx_.dust(player_.position(), static_cast<float>(player_.facing()), player_.sliding() ? 3 : 1);
        dustTimer_ = player_.sliding() ? 0.03f : 0.14f;
    }

    stepTimer_ -= dt;
    if (player_.onGround() && !player_.sliding() && stepTimer_ <= 0 && (input_.left || input_.right || input_.up || input_.down)) {
        play(Sfx::Passo);
        stepTimer_ = 0.26f;
    }

    updateKick(dt);
    if ((input_.recall || input_.recallHeld) && ball_.recall()) {
        player_.playRecall();
        play(Sfx::Apito);
    } else if (input_.recall && ball_.held()) play(Sfx::Bloqueio); // a criança ainda não devolveu
    ball_.update(dt, player_, camera_.x());
    if (ball_.consumeBounce()) play(Sfx::Quique);

    for (auto& e : enemies_) {
        e.update(dt, player_.position(), player_.z(), camera_.x());
        Shot thrown;
        if (e.consumeThrow(thrown)) { hazards_.push_back(thrown); play(thrown.flat ? Sfx::Chute : Sfx::Arremesso); }
        if (e.consumeRoll()) play(Sfx::Skate);
    }
    if (mini_ && mini_->alive()) mini_->update(dt, player_.position(), player_.z(), camera_.x());
    if (fighting()) boss_->update(dt, player_.position(), player_.z(), camera_.x());
    if (keeper_ && guarded(bossHere())) keeper_->update(dt, player_.z(), ball_.live() && ball_.velocity().x > 0, ball_.z());

    resolveBallHits();
    updateExtraBalls(dt);
    updateHazards(dt);
    resolvePlayerDamage();
    updateItems(dt);
    updateCharms();
    updateMusic(dt);
    updateKids(dt);
    updatePublic();
    updatePatrol(dt);

    enemies_.erase(std::remove_if(enemies_.begin(), enemies_.end(),
                                  [](const Enemy& e) { return !e.alive() && e.flash <= 0; }),
                   enemies_.end());

    fx_.update(dt);
    hype_ = std::max(0.0f, hype_ - dt);
    tripleTime_ = std::max(0.0f, tripleTime_ - dt);
    if (combo_.timer > 0 && (combo_.timer -= dt) <= 0) combo_.count = 0;

    const bool canAdvance = arenaClear() && ball_.state() == BallState::NO_PE;
    if (camera_.update(dt, player_.position().x, canAdvance)) spawnArena(camera_.arena());

    if (player_.lives() <= 0) { screen_ = Screen::GameOver; return; }

    const bool lastStage = stage_ + 1 >= static_cast<int>(campaign().size());
    finishStage(dt, lastStage);
}

// Fim de fase: o craque faz a comemoração dele antes de seguir viagem.
void Game::finishStage(float dt, bool lastStage) {
    // Cidade: chegar ao portão com a bola no pé leva ao próximo estádio.
    if (stage().type == StageType::CITY_TRANSITION) {
        if (!leaving_ && !lastStage && camera_.lastArena() && arenaClear() && ball_.state() == BallState::NO_PE &&
            player_.position().x >= (stage().exitX >= 0 ? stage().exitX : camera_.x() + 400)) {
            if (stage().backdrop == Backdrop::RIO) { // embarca no bondinho
                travel_ = 0;
                screen_ = Screen::Travel;
                play(Sfx::Pulo);
                return;
            }
            if (stage().backdrop == Backdrop::PELOURINHO) { // entra no elevador
                ride_.start(player_.look(), player_.position().x, player_.z(), camera_.x());
                screen_ = Screen::Travel;
                play(Sfx::Item);
                return;
            }
            leaving_ = true;
            player_.celebrate();
            play(Sfx::Torcida);
        }
        if (leaving_ && (victoryDelay_ += dt) > 2.4f) {
            play(Sfx::Apito);
            startStage(stage_ + 1, 0, player_.lives());
        }
        return;
    }
    // Estádio: derrotar o boss é gol.
    if (bossHere() == BossKind::NENHUM || !arenaClear()) return;
    if (!bossDown_) {
        bossDown_ = true;
        if (boss_) boss_->shots().clear();
        if (boss_ && keeper_) boss_->giveUp();
        hazards_.clear();
        fx_.banner(theme().goalText, theme().accent, 1.0f);
        fx_.setLift(0);
        fx_.confetti(camera_.x(), 180);
        play(Sfx::Torcida);
        hype_ = 6.0f;
    }
    victoryDelay_ += dt;
    if (victoryDelay_ > 0.9f && !player_.celebrating()) {
        player_.celebrate();
        fx_.setLift(0);
        fx_.confetti(camera_.x(), 120);
    }
    if (victoryDelay_ > 4.2f) {
        screen_ = lastStage ? Screen::Victory : Screen::StageClear;
        if (cityFinal()) newRecord_ = progress_.finish(city_, hitsTaken_, combo_.score);
        if (lastStage) fx_.confetti(camera_.x(), 220);
        play(Sfx::Vitoria);
    }
}

bool Game::strike(Actor& a, int dmg, unsigned id, float dirX, bool returning, bool isMain) {
    const bool crit = isMain && returning && a.kickHitId + 1 == id; // ida + volta
    const int total = dmg + (crit ? 1 : 0);
    const HitResult res = a.takeHit(total, id, dirX);
    if (res == HitResult::Ignored) return false;

    const Rectangle r = a.bounds();
    const Vector2 head{r.x + r.width / 2, r.y - 30};
    const Vector2 mid{head.x, r.y + r.height / 2};
    at(a.pos.x, a.z);
    if (res == HitResult::Blocked) {
        play(Sfx::Bloqueio);
        fx_.sparks(mid, LIGHTGRAY, 6);
        fx_.text(head, "BLOQUEIO", LIGHTGRAY);
        return true;
    }
    if (isMain && !returning) a.kickHitId = id;

    const bool isBig = (mini_ && &a == mini_.get()) || (boss_ && &a == boss_.get()) || (keeper_ && &a == keeper_.get());
    play(Sfx::Acerto);
    impact(isBig ? 4.0f : 2.0f);
    fx_.sparks(mid, ball_.onFire() ? ORANGE : WHITE, crit ? 16 : 8);
    fx_.text(head, TextFormat("%d", total), crit ? ORANGE : WHITE, crit ? 20 : 10);
    if (crit) fx_.text({head.x, head.y - 18}, "CRIT!", YELLOW);
    addCombo(crit ? 30 : 10);
    if (isBig) hype_ = std::max(hype_, 0.8f);

    if (!a.alive()) {
        fx_.smoke(mid);
        fx_.stars(head);
        addCombo(&a == boss_.get() || &a == keeper_.get() ? 5000 : (mini_ && &a == mini_.get()) ? 1000 : 100);
        if (isBig) { shake(7.0f); hype_ = 3.0f; play(Sfx::Torcida); }
    }
    return true;
}

// O capoeirista devolve o primeiro chute normal; BOMBA, fogo, carrinho e a volta da bola passam.
bool Game::returnedByCapoeira() {
    if (ball_.state() != BallState::VOANDO || ball_.onFire() || ball_.power()) return false;
    for (auto& e : enemies_) {
        if (!e.alive() || !e.canReturn() || !sameLine(ball_.z(), e.z) ||
            !CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS + 3, e.bounds())) continue;
        e.returnBall();
        ball_.parry(player_.position().x >= e.pos.x ? 1.0f : -1.0f);
        at(e.pos.x, e.z);
        fx_.text({e.pos.x, e.pos.y - 92}, "DEVOLVEU!", ORANGE, 20);
        fx_.sparks({e.pos.x, e.pos.y - 30}, SKYBLUE, 6);
        play(Sfx::Bloqueio);
        return true;
    }
    return false;
}

// Bola na rede: a torcida vibra e o goleiro cansa.
void Game::scoreGoal(int dmg, unsigned id, float z) {
    strike(*keeper_, dmg, id, 1.0f, false, false);
    at(goalX(z), z);
    fx_.text({goalX(z) - 85, cfg::GROUND_Y - 104}, "GOL!", YELLOW, 30);
    fx_.stars({goalX(z), cfg::GROUND_Y - 40});
    play(Sfx::Torcida);
    hype_ = std::max(hype_, 1.6f);
    if (keeper_->alive() && keeper_->tired()) boss_->enrage();
}

// Zagueiro trava o chute com o corpo; goleiro defende o que chega na linha dele; o resto é gol.
// BOMBA, bicicleta e fogo derrubam os dois.
void Game::resolveDuel() {
    const bool returning = ball_.state() == BallState::VOLTANDO, strong = ball_.power() || ball_.onFire();
    if (!returning && !ball_.live()) return;
    auto touches = [&](const Actor& a) {
        return sameLine(ball_.z(), a.z, 12) && CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS, a.bounds());
    };
    auto say = [&](const Actor& a, const char* msg, Color c) {
        at(a.pos.x, a.z);
        const float x = std::clamp(a.pos.x, camera_.x() + 100, camera_.x() + cfg::LOGICAL_W - 100);
        fx_.text({x, cfg::GROUND_Y - 92}, msg, c, 20);
        fx_.sparks({a.pos.x, cfg::GROUND_Y - 28}, LIGHTGRAY, 6);
    };
    const float away = player_.position().x >= boss_->pos.x ? 1.0f : -1.0f;

    if (boss_->blocking() && touches(*boss_)) {
        const HitResult res = boss_->takeHit(strong ? cfg::BLOCKER_HP : 1, ball_.attackId(), ball_.velocity().x);
        const bool fell = boss_->hp <= 0;
        if (fell) {
            boss_->fall();
            say(*boss_, "CAMINHO LIVRE!", YELLOW);
            play(Sfx::Quebra);
            impact(3.0f);
            addCombo(50);
        }
        if (!returning && !strong) {
            ball_.parry(away);
            if (!fell) say(*boss_, "TRAVOU!", ORANGE);
            play(Sfx::Bloqueio);
            return;
        }
        if (res == HitResult::Damaged && !fell) play(Sfx::Acerto);
    }
    if (touches(*keeper_) && (keeper_->guarding() || returning)) {
        if (returning) strike(*keeper_, ball_.damage(), ball_.attackId(), ball_.velocity().x, true, true); // bumerangue pelas costas
        else if (strong) {
            strike(*keeper_, ball_.damage(), ball_.attackId(), ball_.velocity().x, false, true);
            if (keeper_->alive()) {                      // rebote: gol aberto
                keeper_->knock(cfg::KEEPER_DOWN);
                ball_.parry(-1.0f);
                say(*keeper_, "GOL ABERTO!", YELLOW);
                play(Sfx::Quebra);
            }
        } else {
            keeper_->save();
            ball_.parry(-1.0f);
            say(*keeper_, "DEFENDEU!", SKYBLUE);
            play(Sfx::Bloqueio);
        }
        if (keeper_->alive() && keeper_->tired()) boss_->enrage();
        return;
    }
    if (returning || ball_.position().x < goalX(ball_.z())) return;
    if (ball_.position().y < cfg::GROUND_Y - cfg::GOAL_HEIGHT) { // alto demais
        ball_.parry(-1.0f);
        say(*keeper_, "NA TRAVE!", RAYWHITE);
        play(Sfx::Bloqueio);
        return;
    }
    const unsigned id = ball_.attackId();
    const float z = ball_.z();
    ball_.net();
    scoreGoal(cfg::GOAL_DAMAGE + (strong ? 1 : 0), id, z);
}

void Game::resolveBallHits() {
    if (duel()) { resolveDuel(); return; }
    if (!ball_.dangerous() || returnedByCapoeira()) return;
    const bool returning = ball_.state() == BallState::VOLTANDO;
    auto hit = [&](Actor& a) {
        if (!a.alive() || !sameLine(ball_.z(), a.z) || !CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS + 1, a.bounds())) return;
        if (strike(a, ball_.damage(), ball_.attackId(), ball_.velocity().x, returning, true)) ball_.deflect();
    };

    for (auto& e : enemies_) {
        if (!returning && hitBoard(e, ball_.position(), ball_.z(), ball_.velocity().x, ball_.power() || ball_.onFire())) {
            ball_.parry(-ball_.velocity().x > 0 ? 1.0f : -1.0f);
            return;
        }
        hit(e);
    }
    if (mini_) hit(*mini_);
    if (fighting() && !guarded(bossHere())) hit(*boss_);
}

// Bolas do Chute Triplo: somem ao acertar algo ou ao acabar o tempo.
void Game::updateExtraBalls(float dt) {
    const float r = cfg::BALL_RADIUS - 1;
    for (auto& b : extras_) {
        b.life -= dt;
        b.vel.y += cfg::BALL_GRAVITY * dt;
        b.pos.x += b.vel.x * dt;
        b.pos.y += b.vel.y * dt;
        b.z = std::clamp(b.z + b.vz * dt, cfg::Z_MIN, cfg::Z_MAX);
        if (b.pos.y > cfg::GROUND_Y - r) { b.pos.y = cfg::GROUND_Y - r; b.vel.y = -std::fabs(b.vel.y) * cfg::BALL_BOUNCE; }
        if (b.pos.x < camera_.x() || b.pos.x > camera_.x() + cfg::LOGICAL_W) b.vel.x = -b.vel.x;

        auto hit = [&](Actor& a) {
            if (b.life > 0 && a.alive() && sameLine(b.z, a.z) && CheckCollisionCircleRec(b.pos, r + 1, a.bounds()) &&
                strike(a, cfg::BALL_DAMAGE, b.id, b.vel.x, false, false))
                b.life = 0;
        };
        for (auto& e : enemies_) {
            if (b.life > 0 && hitBoard(e, b.pos, b.z, b.vel.x, false)) b.life = 0;
            hit(e);
        }
        if (mini_) hit(*mini_);
        if (duel()) { // o zagueiro e o goleiro também seguram as bolas extras
            auto stopped = [&](const Actor& a) { return sameLine(b.z, a.z, 12) && CheckCollisionCircleRec(b.pos, r, a.bounds()); };
            if (b.life <= 0) continue;
            if ((boss_->blocking() && stopped(*boss_)) || (keeper_->guarding() && stopped(*keeper_))) b.life = 0;
            else if (b.pos.x >= goalX(b.z)) { b.life = 0; scoreGoal(1, b.id, b.z); }
        } else if (fighting() && !guarded(bossHere())) hit(*boss_);
    }
    extras_.erase(std::remove_if(extras_.begin(), extras_.end(),
                                 [](const ExtraBall& b) { return b.life <= 0; }), extras_.end());
}

// Cones/garrafas dos gandulas; a bola destrói estes e os passes do boss.
void Game::updateHazards(float dt) {
    auto destroy = [&](Shot& s) {
        bool hit = ball_.dangerous() && sameLine(ball_.z(), s.z) &&
                   CheckCollisionCircles(ball_.position(), cfg::BALL_RADIUS, s.pos, Shot::RADIUS);
        for (const auto& b : extras_)
            hit = hit || (sameLine(b.z, s.z) && CheckCollisionCircles(b.pos, cfg::BALL_RADIUS, s.pos, Shot::RADIUS));
        if (!s.alive || !hit) return;
        at(s.pos.x, s.z);
        s.alive = false;
        fx_.sparks(s.pos, ORANGE, 8);
        play(Sfx::Acerto);
        addCombo(20);
    };
    for (auto& s : hazards_) {
        if (!s.flat) s.vel.y += 500.0f * dt;
        s.pos.x += s.vel.x * dt;
        s.pos.y += s.vel.y * dt;
        s.z += s.vz * dt;
        destroy(s);
        if (s.flat && (s.pos.x < camera_.x() - 10 || s.pos.x > camera_.x() + cfg::LOGICAL_W + 10)) s.alive = false;
        if (s.alive && s.vel.y > 0 && s.pos.y >= cfg::GROUND_Y - Shot::RADIUS) {
            s.alive = false;
            at(s.pos.x, s.z);
            fx_.dust(s.pos, 0, 6);
        }
    }
    hazards_.erase(std::remove_if(hazards_.begin(), hazards_.end(),
                                  [](const Shot& s) { return !s.alive; }), hazards_.end());
    if (boss_)
        for (auto& s : boss_->shots()) destroy(s);
}

void Game::resolvePlayerDamage() {
    const Rectangle pr = player_.bounds();
    const float pz = player_.z();
    auto hurtFrom = [&](float srcX) {
        if (!player_.hurt(player_.position().x >= srcX ? 1.0f : -1.0f)) return;
        impact(5.0f);
        ++hitsTaken_;
        charging_ = false;
        charge_ = 0;
        at(player_.position().x, player_.z());
        play(Sfx::Dano);
        fx_.sparks(player_.chest(), RED, 12);
        combo_.count = 0; // apanhar zera o combo
    };

    for (auto& e : enemies_) {
        if (!e.alive() || !sameLine(pz, e.z, 12) || !CheckCollisionRecs(pr, e.bounds())) continue;
        if (player_.sliding()) {
            if (!e.stunned()) {
                e.stun(static_cast<float>(player_.facing()));
                at(e.pos.x, e.z);
                fx_.stars({e.pos.x, e.pos.y - 40});
                play(Sfx::Acerto);
                impact(2.0f);
                addCombo(20);
            }
        } else if (e.harmful()) hurtFrom(e.pos.x);
    }
    for (auto& s : hazards_)
        if (s.alive && sameLine(pz, s.z, 11) && CheckCollisionCircleRec(s.pos, Shot::RADIUS - 1, pr)) hurtFrom(s.pos.x);
    if (duel() && keeper_->guarding() && player_.sliding() && sameLine(pz, keeper_->z, 12) &&
        CheckCollisionRecs(pr, keeper_->bounds())) { // carrinho no goleiro
        keeper_->knock(cfg::KEEPER_DOWN);
        at(keeper_->pos.x, keeper_->z);
        fx_.stars({keeper_->pos.x, cfg::GROUND_Y - 40});
        play(Sfx::Acerto);
        impact(2.0f);
        addCombo(20);
    }
    if (mini_ && mini_->harmful() && sameLine(pz, mini_->z, 12) && CheckCollisionRecs(pr, mini_->bounds())) hurtFrom(mini_->pos.x);

    if (duel() && player_.sliding() && boss_->blocking() && sameLine(pz, boss_->z, 12) && CheckCollisionRecs(pr, boss_->bounds())) {
        boss_->fall();                                   // carrinho no zagueiro abre o caminho
        at(boss_->pos.x, boss_->z);
        fx_.stars({boss_->pos.x, cfg::GROUND_Y - 40});
        play(Sfx::Acerto);
        impact(2.0f);
        addCombo(20);
    }
    if (fighting()) {
        if (boss_->harmful() && sameLine(pz, boss_->z, 12) && CheckCollisionRecs(pr, boss_->bounds())) hurtFrom(boss_->pos.x);
        for (auto& s : boss_->shots())
            if (s.alive && sameLine(pz, s.z, 11) && CheckCollisionCircleRec(s.pos, Shot::RADIUS - 1, pr)) hurtFrom(s.pos.x);
        if (boss_->consumeLanding()) {
            shake(6.0f);
            play(Sfx::Quebra);
            at(boss_->pos.x, boss_->z);
            fx_.dust(boss_->pos, 1, 12);
            fx_.dust(boss_->pos, -1, 12);
            const float dx = player_.position().x - boss_->pos.x;
            const bool low = player_.position().y > cfg::GROUND_Y - 18;
            // O carrinho dá invencibilidade também contra a onda de choque.
            if (low && sameLine(pz, boss_->z, 26) && dx > -boss_->shockRadius() && dx < boss_->shockRadius()) hurtFrom(boss_->pos.x);
        }
    }
}

void Game::dropPower(Vector2 from, float z, PowerType type) { powers_.push_back({from, -170.0f, type, true, z}); }

void Game::collect(PowerType type) {
    const Vector2 p{player_.position().x, player_.position().y - 90};
    play(Sfx::Item);
    at(player_.position().x, player_.z());
    fx_.stars(player_.chest());
    switch (type) {
    case PowerType::Fogo:   ball_.ignite(); fx_.text(p, "BOLA DE FOGO!", ORANGE); break;
    case PowerType::Triplo: tripleTime_ = cfg::TRIPLE_DURATION; fx_.text(p, "CHUTE TRIPLO!", SKYBLUE); break;
    case PowerType::Energetico:
        if (player_.lives() < cfg::PLAYER_MAX_LIVES) { player_.heal(); fx_.text(p, "+1 VIDA", LIME); }
        else { player_.boost(); fx_.text(p, "TURBO!", LIME); }
        break;
    }
}

void Game::updateItems(float dt) {
    const bool ballLive = ball_.dangerous();
    if (cage_.present && !cage_.open) {
        const Rectangle r{cage_.x - 31, cfg::GROUND_Y - 68, 62, 68};
        const bool byBall = ballLive && CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS, r);
        if (byBall || CheckCollisionRecs(player_.bounds(), r)) {
            cage_.open = true;
            tech_.running = true;
            at(cage_.x, 0);
            dropPower({cage_.x + 30, cfg::GROUND_Y - 36}, 0, PowerType::Triplo);
            if (player_.lives() <= 2) dropPower({cage_.x - 30, cfg::GROUND_Y - 36}, 0, PowerType::Energetico);
            impact(6.0f);
            fx_.debris({cage_.x, cfg::GROUND_Y - 20}, GRAY);
            fx_.smoke({cage_.x, cfg::GROUND_Y - 16});
            play(Sfx::Quebra);
        }
    }
    // Caixas: quebram com a bola ou com o carrinho.
    for (auto& c : crates_) {
        if (!c.intact) continue;
        const Rectangle r{c.x - 13, cfg::GROUND_Y - 26, 26, 26};
        const bool byBall = ballLive && sameLine(ball_.z(), c.z, 18) && CheckCollisionCircleRec(ball_.position(), cfg::BALL_RADIUS, r);
        if (byBall || (player_.sliding() && sameLine(player_.z(), c.z, 18) && CheckCollisionRecs(player_.bounds(), r))) {
            c.intact = false;
            dropPower({c.x, cfg::GROUND_Y - 18}, c.z, c.drop);
            at(c.x, c.z);
            impact(2.5f);
            fx_.debris({c.x, cfg::GROUND_Y - 9}, BROWN);
            play(Sfx::Quebra);
        }
    }
    if (tech_.running) {
        tech_.time += dt;
        if (tech_.time > 0.6f) tech_.pos.x -= 150.0f * dt; // agradece e sai correndo
        if (tech_.pos.x < camera_.x() - 20) tech_.running = false;
    }
    for (auto& p : powers_) {
        p.vy += 420.0f * dt;
        p.pos.y += p.vy * dt;
        if (p.pos.y > cfg::GROUND_Y - 8) { p.pos.y = cfg::GROUND_Y - 8; p.vy = 0; }
        if (p.active && sameLine(p.z, player_.z(), 18) && CheckCollisionCircleRec(p.pos, 8, player_.bounds())) {
            p.active = false;
            collect(p.type);
        }
    }
    powers_.erase(std::remove_if(powers_.begin(), powers_.end(),
                                 [](const PowerUp& p) { return !p.active; }), powers_.end());
}
