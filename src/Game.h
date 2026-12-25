#pragma once
#include <algorithm>
#include <memory>
#include <vector>
#include "Audio.h"
#include "Ball.h"
#include "Boss.h"
#include "CameraController.h"
#include "Kid.h"
#include "Enemy.h"
#include "Input.h"
#include "Particles.h"
#include "StageData.h"
#include "Player.h"
#include "Progress.h"
#include "Ride.h"
#include "Creator.h"

enum class Screen { Title, Select, Create, Map, Travel, Playing, Paused, GameOver, StageClear, Victory };

struct Cage { float x = 0; bool present = false, open = false; };
struct Technician { Vector2 pos{0, cfg::GROUND_Y}; bool running = false; float time = 0; };
struct PowerUp { Vector2 pos{0, 0}; float vy = 0; PowerType type = PowerType::Fogo; bool active = true; float z = 0; };
struct Crate { float x = 0, z = 0; PowerType drop = PowerType::Fogo; bool intact = true; };
struct ExtraBall { Vector2 pos, vel; float life; unsigned id; float z = 0, vz = 0; };
// Quadriciclo da polícia na orla: passa de vez em quando e vem na hora se o craque acertar alguém do público.
struct Patrol { float x = 0, timer = 0, target = 0, stop = 0; int dir = -1, warnings = 0; bool on = false, noticed = false, called = false; };
struct Combo { int count = 0, best = 0, score = 0; float timer = 0;
    int multiplier() const { const int m = 1 + count / 3; return m > cfg::COMBO_MAX_MULT ? cfg::COMBO_MAX_MULT : m; } };

class Game {
public:
    Game();

    void feedInput(const Input& in);   // chamado uma vez por quadro
    void step(float dt);               // passo fixo de simulação
    void menu(bool confirm, bool restart, bool pause, bool skipArena, bool skipStage = false);
    void animate(float dt) { clock_ += dt; pickTime_ += dt; }  // cenário se move mesmo em menus
    void draw() const;                 // desenha na resolução lógica
    void toggleDebug() { debug_ = !debug_; }

    void newGame();
    void startStage(int stage, int arena, int lives);
    const StageConfig& stage() const { return campaign()[stage_]; }
    const BroadcastTheme& theme() const { return themeFor(stage().region); }
    int stageIndex() const { return stage_; }
    void navigate(const MenuInput& in); // escolha do craque e editor
    bool typing() const { return screen_ == Screen::Create && creator_.typing(); }
    std::vector<Sfx> takeSounds() { std::vector<Sfx> out; out.swap(sounds_); return out; }
    const Combo& combo() const { return combo_; }
    const std::vector<PowerUp>& powerUps() const { return powers_; }
    const std::vector<Crate>& crates() const { return crates_; }

    Screen screen() const { return screen_; }
    const Player& player() const { return player_; }
    const Ball& ball() const { return ball_; }
    const CameraController& camera() const { return camera_; }
    const std::vector<Enemy>& enemies() const { return enemies_; }
    const MiniBoss* miniBoss() const { return mini_.get(); }
    const Boss* boss() const { return boss_.get(); }
    const Keeper* keeper() const { return keeper_.get(); }
    const Cage& cage() const { return cage_; }
    float charge() const { return std::min(1.0f, charge_ / cfg::CHARGE_TIME); } // 1 = BOMBA pronta
    const Ride& ride() const { return ride_; }
    int charmsFound() const { return charmsFound_; }
    const std::vector<Kid>& kids() const { return kids_; }
    const Patrol& patrol() const { return patrol_; }
    const char* music() const;          // trilha e som de fundo do lugar, em assets/musica
    const char* ambience() const;
    int hitsTaken() const { return hitsTaken_; }
    bool arenaClear() const;

private:
    void spawnArena(int arena);
    void updateWorld(float dt);
    void resolveBallHits();
    void resolvePlayerDamage();
    void updateItems(float dt);
    void updateExtraBalls(float dt);
    void updateHazards(float dt);
    void updateKick(float dt);
    void kickBall(bool power, bool bicycle);
    float aimZ() const;                 // direção do chute em profundidade
    // Duelo final: goleiro no gol (o chefão) e zagueiro na frente.
    bool duel() const { return keeper_ && keeper_->alive() && guarded(bossHere()); }
    bool fighting() const { return boss_ && boss_->alive() && bossHere() != BossKind::NENHUM; }
    float goalX(float z) const { return stage().arenas.back().camX + cfg::GOAL_X + z * cfg::GOAL_SLOPE; }
    void resolveDuel();                 // bola contra zagueiro, goleiro e rede
    void scoreGoal(int dmg, unsigned id, float z);
    bool returnedByCapoeira();
    void updateCharms();
    void updateMusic(float dt);
    void updateKids(float dt);
    void updatePublic();                // carrinho ou bolada em quem está assistindo
    void callPolice(float x);
    void updatePatrol(float dt);
    bool hitBoard(Enemy& e, Vector2 at, float z, float dirX, bool strong); // a prancha segurou?
    void arriveAtStadium();
    void at(float x, float z) { fx_.setLift(lift(x, z)); } // altura dos próximos efeitos
    float lift(float x, float z) const;
    // Aplica um golpe da bola em um alvo; retorna true se encostou de forma válida.
    bool strike(Actor& a, int dmg, unsigned id, float dirX, bool returning, bool isMain);
    void addCombo(int points);
    void dropPower(Vector2 at, float z, PowerType type);
    void collect(PowerType type);
    void play(Sfx s);
    void impact(float shake = 1.5f);
    void shake(float amount) { camera_.shake(amount * theme().shakeMult); }
    BossKind bossHere() const { return stage().arenas[camera_.arena()].boss; }
    void applySurfaces();
    void confirmPick();
    void openCreator();
    void finishStage(float dt, bool lastStage);
    std::string localKit(Scenery s, EnemyType type, int i);
    std::string rioKit(const char* place, int looks, std::vector<int>& bag); // sorteia sem repetir
    bool cityFinal() const { return stage_ == cities()[city_].lastStage; }
    const Area* area() const;
    const char* areaName() const;
    void drawPatrol() const;
    void drawGoal(bool front) const;
    static int pickCount() { return static_cast<int>(roster::stars().size()) + 1; }
    bool customPicked() const { return pick_ + 1 == pickCount(); }
    Look pickLook(int i) const;
    float celebrationZoom() const;      // 0 = normal, 1 = câmera fechada no craque
    void drawEntities() const;
    void drawCrate(const Crate& c) const;
    void drawPower(const PowerUp& p) const;
    void drawHazard(const Shot& s) const;
    void drawHints() const;
    void drawCharm(const Charm& c) const;
    void drawMap() const;               // MapScreen.cpp
    void drawCityResult() const;

    void drawBackground(float camX) const;
    void drawProps() const;
    void drawHud() const;
    void drawSelect() const;
    void drawCards() const;
    void drawOverlay() const;

    Screen screen_ = Screen::Title;
    Input input_;
    Player player_;
    Creator creator_;
    int pick_ = 0;
    float pickTime_ = 0;
    Ball ball_;
    CameraController camera_;
    std::vector<Enemy> enemies_;
    std::unique_ptr<MiniBoss> mini_;
    std::unique_ptr<Boss> boss_;
    std::unique_ptr<Keeper> keeper_;
    Progress progress_;
    Ride ride_;
    std::vector<Kid> kids_;
    Patrol patrol_;
    std::vector<int> courtBag_, hillBag_, beachBag_;
    std::vector<Charm> charms_;     // fitinhas que faltam pegar
    int city_ = 0, hitsTaken_ = 0, charmsFound_ = 0, beat_ = 0;
    float beatTime_ = 0;
    bool newRecord_ = false, charging_ = false;
    float charge_ = 0, travel_ = 0, arrival_ = 0; // arrival_: transporte indo embora na chegada
    Cage cage_;
    Technician tech_;
    std::vector<PowerUp> powers_;
    std::vector<Crate> crates_;
    std::vector<ExtraBall> extras_;
    std::vector<Shot> hazards_;   // cones e garrafas
    Particles fx_;
    Combo combo_;
    std::vector<Sfx> sounds_;
    float tripleTime_ = 0, hype_ = 0, dustTimer_ = 0, stepTimer_ = 0;
    unsigned extraId_ = 0x80000000u;
    bool bossDown_ = false, leaving_ = false;
    int stage_ = 0;
    float intro_ = 0, clock_ = 0;
    float hitstop_ = 0, time_ = 0, victoryDelay_ = 0;
    bool debug_ = false;
};
