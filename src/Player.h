#pragma once
#include "raylib.h"
#include "Input.h"
#include "Constants.h"
#include "Roster.h"

class Player {
public:
    void reset(float x);
    void update(const Input& in, float dt, float camX);
    // Retorna true se o dano foi aplicado (false se invencível).
    bool hurt(float knockDir);
    void heal();
    void setLives(int n) { lives_ = n < 1 ? 1 : (n > cfg::PLAYER_MAX_LIVES ? cfg::PLAYER_MAX_LIVES : n); }
    void setTraction(float t) { traction_ = t; }
    void limitX(float maxX) { if (pos_.x > maxX) pos_.x = maxX; } // não entra no gol
    void boost() { boost_ = cfg::BOOST_DURATION; }
    float boostTime() const { return boost_; }
    void setLook(const Look& l) { look_ = l; }
    const Look& look() const { return look_; }
    void setBarefoot(bool b) { barefoot_ = b; }  // descalço na rua, chuteira no estádio
    void playKick(bool bicycle) { kick_ = cfg::KICK_TIME * (bicycle ? 1.5f : 1.0f); bicycle_ = bicycle; }
    void setCharge(float c) { charge_ = c; }    // 0..1, só visual e velocidade
    void playRecall() { recall_ = 0.3f; }
    void celebrate() { celebrating_ = true; }
    bool celebrating() const { return celebrating_; }
    float celebrationTime() const { return celebration_; }
    void draw() const;

    Rectangle bounds() const;
    Vector2 position() const { return pos_; }   // centro dos pés
    float z() const { return z_; }              // profundidade: negativo = fundo
    Vector2 foot() const;                       // onde a bola fica presa
    Vector2 chest() const;                      // alvo da bola voltando
    int  facing() const { return facing_; }
    int  lives() const { return lives_; }
    bool sliding() const { return slideTime_ > 0.0f; }
    bool onGround() const { return onGround_; }

private:
    Vector2 pos_{60.0f, cfg::GROUND_Y};
    Vector2 vel_{0, 0};
    float z_ = 0, charge_ = 0;
    int   facing_ = 1;
    int   lives_ = cfg::PLAYER_START_LIVES;
    bool  onGround_ = true;
    float slideTime_ = 0, slideCooldown_ = 0, invuln_ = 0, stagger_ = 0, walked_ = 0, idle_ = 0, depthMove_ = 0, flash_ = 0, boost_ = 0, traction_ = 1.0f;
    float kick_ = 0, recall_ = 0, celebration_ = 0;
    bool  celebrating_ = false, barefoot_ = false, bicycle_ = false;
    Look  look_ = roster::stars().front();
};
