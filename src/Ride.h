#pragma once
// Salvador: descida do Elevador Lacerda e corrida de mototáxi até a Fonte Nova.
#include <vector>
#include "Audio.h"
#include "Input.h"
#include "Roster.h"

class Ride {
public:
    void start(const Look& look, float heroX, float heroZ, float camX);
    // O craque é passageiro: cima/baixo pedem para o piloto trocar de faixa.
    void update(float dt, const Input& in, std::vector<Sfx>& sounds);
    void skip() { stage_ = Stage::Done; }
    bool done() const { return stage_ == Stage::Done; }
    bool riding() const { return stage_ == Stage::Road; }
    int  ribbons() const { return got_; }
    int  total() const { return total_; }
    bool lifeBonus() const { return got_ >= goal(); }  // ganha vida se pegar quase todas
    float bikeZ() const { return z_; }
    float distance() const { return road_; }
    void draw() const;                                  // tela inteira, em pixels

    static void drawBike(float x, float y, float spin, const Look* rider); // roda de trás em x, chão em y
    static void flag(float u);                          // bandeirão que cobre a tela em u = 0.5

private:
    enum class Stage { Enter, Down, Mount, Road, Flag, Done };
    struct Item { float x, z; bool hole, taken; };
    int  goal() const { return total_ * 3 / 4; }
    void go(Stage s) { stage_ = s; t_ = 0; }
    void drawEnter() const;
    void drawDown() const;
    void drawRoad() const;

    Stage stage_ = Stage::Done;
    Look  look_;
    std::vector<Item> items_;
    float t_ = 0, clock_ = 0, heroX_ = 0, heroZ_ = 0, camX_ = 0;
    float road_ = 0, speed_ = 0, z_ = 8, bump_ = 0, pop_ = 0;
    int   got_ = 0, total_ = 0;
};
