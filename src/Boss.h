#pragma once
#include <vector>
#include "Enemy.h"
#include "StageData.h"

// Zagueiro Violento: avisa, dá um carrinho rápido e fica vulnerável.
class MiniBoss : public Actor {
public:
    enum class State { Enter, Stalk, Telegraph, Slide, Vulnerable };

    explicit MiniBoss(float x, int life = cfg::MINIBOSS_HP);
    void update(float dt, Vector2 playerPos, float playerZ, float camX);
    Rectangle bounds() const override;
    bool harmful() const { return alive() && state_ != State::Vulnerable; }
    State state() const { return state_; }
    void draw() const;

protected:
    bool canBeDamaged(float) const override { return state_ == State::Vulnerable; }

private:
    void go(State s, float time) { state_ = s; timer_ = time; }
    void think(float dt, Vector2 playerPos, float playerZ, float camX);
    State state_ = State::Enter;
    float timer_ = 0, anim_ = 0, walked_ = 0;
    int   dir_ = -1;
};

// Craque do Estádio. Nos duelos com goleiro ele é o zagueiro: fecha a frente, trava chutes e dá o bote.
class Boss : public Actor {
public:
    enum class State { Enter, Idle, TelegraphShot, Shooting, TelegraphJump, Jumping,
                       TelegraphDash, Dashing, TelegraphRain, Raining, Recover, PhaseChange, Fallen, Beaten };
    enum class Attack { Rasteiro, Pulo, Arrancada, Chuva };

    Boss(float x, BossKind kind);
    BossKind kind() const { return kind_; }
    void update(float dt, Vector2 playerPos, float playerZ, float camX);
    Rectangle bounds() const override;
    bool phase2() const { return phase2_; }
    State state() const { return state_; }
    bool harmful() const { return alive() && !idleHands() && !returning_; }
    bool blocking() const { return state_ != State::Fallen && state_ != State::Beaten; }
    void fall();                        // zagueiro no chão: caminho livre por uns segundos
    void enrage();                      // goleiro cansado: o zagueiro aperta
    void giveUp() { shots_.clear(); pos.y = cfg::GROUND_Y; state_ = State::Beaten; }
    // True uma única vez, no instante em que o pulo aterrissa.
    bool consumeLanding();
    float shockRadius() const;
    float jumpZ() const { return jumpToZ_; }
    std::vector<Shot>& shots() { return shots_; }
    const std::vector<Shot>& shots() const { return shots_; }
    void draw() const;
    void drawWarnings(float camX) const;

protected:
    bool canBeDamaged(float) const override { return !idleHands(); }

private:
    void go(State s, float time) { state_ = s; timer_ = time; duration_ = time; }
    bool idleHands() const { return state_ == State::PhaseChange || state_ == State::Enter || !blocking(); }
    void think(float dt, Vector2 playerPos, float playerZ, float camX);
    void mark(float dt, Vector2 playerPos, float playerZ, float minX, float maxX); // marcação do zagueiro
    void fireLow();
    void fireLob(float targetX, float targetZ);
    void updateShots(float dt, float camX);

    State state_ = State::Enter;
    std::vector<Shot> shots_;
    float timer_ = 0, duration_ = 0, anim_ = 0, walked_ = 0, shock_ = 0, shockX_ = 0;
    float jumpFrom_ = 0, jumpTo_ = 0, jumpToZ_ = 0;
    bool  phase2_ = false, landed_ = false, lobPending_ = false, returning_ = false;
    int   dir_ = -1;
    BossKind kind_;
    std::vector<Attack> pattern_;
    std::size_t next_ = 0;
    int   rainLeft_ = 0;

};

// O verdadeiro chefão: goleiro em cima da linha. Cada gol cansa ele; BOMBA, bicicleta e fogo derrubam.
class Keeper : public Actor {
public:
    explicit Keeper(float goalX, BossKind blocker); // cada zagueiro tem o seu goleiro
    // shot: há um chute a caminho, na linha ballZ.
    void update(float dt, float playerZ, bool shot, float ballZ);
    bool guarding() const { return alive() && down_ <= 0.0f; }
    bool tired() const { return hp <= maxHp / 2; }
    void save() { save_ = 0.45f; }
    void knock(float time) { down_ = time; flash = cfg::FLASH_TIME; }
    const char* name() const;
    void draw() const;

private:
    bool  tall_ = false;   // Didá: pula mais rápido na bola
    float goalX_, down_ = 0, save_ = 0, walked_ = 0, anim_ = 0, shotTime_ = 0;
    bool  diving_ = false;
};
