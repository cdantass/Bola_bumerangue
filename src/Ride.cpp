#include "Ride.h"
#include <algorithm>
#include <cmath>
#include "Backdrop.h"
#include "Constants.h"
#include "Sprites.h"
#include "rlgl.h"

namespace {
constexpr float ENTER = 1.1f, DOWN = 4.4f, MOUNT = 2.6f, FLAG = 0.7f; // duração de cada parte
constexpr float SPEED = 205.0f, LANE_SPEED = 95.0f, BIKE_X = 130.0f;   // unidades do mundo
constexpr float ROAD_END = 2990.0f;                                    // o estádio fica no meio da tela
constexpr float ROAD_TOP = -20.0f, ROAD_BOTTOM = 28.0f;
constexpr float LAND_Y = cfg::GROUND_Y * cfg::VIEW;
constexpr float SHAFT_X = 200.0f;                                      // cabine do elevador, em pixels

float smooth(float u) { u = std::clamp(u, 0.0f, 1.0f); return u * u * (3 - 2 * u); }

void label(const char* s, float x, float y, int size, Color c) {
    const int ix = static_cast<int>(x) - MeasureText(s, size) / 2, iy = static_cast<int>(y);
    DrawText(s, ix + 1, iy + 1, size, BLACK);
    DrawText(s, ix, iy, size, c);
}
} // namespace

void Ride::start(const Look& look, float heroX, float heroZ, float camX) {
    *this = Ride();
    look_ = look;
    heroX_ = heroX;
    heroZ_ = heroZ;
    camX_ = camX;
    go(Stage::Enter);
    // Trechos de fitinhas com um buraco na faixa ao lado: desenho fixo, dá para decorar.
    const float lanes[] = {-14, 6, 24};
    for (int i = 0; i < 9; ++i) {
        const float x = 560 + i * 262.0f;
        const int a = (i * 2 + 1) % 3, b = (a + 1 + i % 2) % 3;
        for (int k = 0; k < 4; ++k) items_.push_back({x + k * 26, lanes[a], false, false});
        items_.push_back({x + 40, lanes[b], true, false});
        if (i % 3 == 2) items_.push_back({x + 176, lanes[a], true, false});
    }
    total_ = 36;
}

void Ride::update(float dt, const Input& in, std::vector<Sfx>& sounds) {
    const float before = t_;
    t_ += dt;
    clock_ += dt;
    bump_ = std::max(0.0f, bump_ - dt);
    pop_ = std::max(0.0f, pop_ - dt);
    auto at = [&](float when) { return before < when && t_ >= when; };
    switch (stage_) {
    case Stage::Enter:
        if (t_ >= ENTER) { go(Stage::Down); sounds.push_back(Sfx::Quique); }
        break;
    case Stage::Down:
        if (t_ >= DOWN) { go(Stage::Mount); sounds.push_back(Sfx::Item); }
        break;
    case Stage::Mount:
        if (at(1.0f)) sounds.push_back(Sfx::Pulo);
        if (at(1.6f)) sounds.push_back(Sfx::Motor);
        if (t_ >= MOUNT) go(Stage::Road);
        break;
    case Stage::Road: {
        const bool braking = road_ > ROAD_END - 260;
        const float wanted = braking ? 60.0f + (ROAD_END - road_) * 0.55f : SPEED * (bump_ > 0 ? 0.55f : 1.0f);
        speed_ += std::clamp(wanted - speed_, -320.0f * dt, 180.0f * dt);
        road_ += speed_ * dt;
        const float dir = (in.down ? 1.0f : 0.0f) - (in.up ? 1.0f : 0.0f);
        z_ = std::clamp(z_ + dir * LANE_SPEED * dt, ROAD_TOP, ROAD_BOTTOM);
        for (Item& i : items_) {
            const float x = i.x - road_ - BIKE_X;           // distância até a roda de trás
            if (i.taken || x < -8 || x > 92 || std::fabs(i.z - z_) > (i.hole ? 7.0f : 11.0f)) continue;
            if (i.hole && x > 80) continue;                 // só quando a roda da frente chega nele
            i.taken = true;
            if (i.hole) { bump_ = 0.5f; got_ = std::max(0, got_ - 2); sounds.push_back(Sfx::Quebra); }
            else { ++got_; pop_ = 0.25f; sounds.push_back(Sfx::Fitinha); }
        }
        if (road_ >= ROAD_END) { go(Stage::Flag); sounds.push_back(Sfx::Torcida); }
        break;
    }
    case Stage::Flag:
        if (t_ >= FLAG) go(Stage::Done);
        break;
    case Stage::Done: break;
    }
}

void Ride::drawBike(float x, float y, float spin, const Look* rider) {
    x = std::round(x);
    y = std::round(y);
    DrawEllipse(static_cast<int>(x + 57), static_cast<int>(y), 84, 5, {12, 12, 40, 95});
    const float left = x - 27, top = y - 93;
    DrawTexture(backdrop::texture("salvador/moto.png"), static_cast<int>(left), static_cast<int>(top), WHITE);
    for (float wx : {27.0f, 140.0f})                        // raios girando
        for (int k = 0; k < 3; ++k) {
            const float a = spin + k * PI / 3;
            DrawLineEx({left + wx - std::cos(a) * 10, top + 73 - std::sin(a) * 10}, {left + wx + std::cos(a) * 10, top + 73 + std::sin(a) * 10}, 1, {70, 74, 86, 255});
        }
    const int breath = static_cast<int>(std::fabs(spin) * 0.4f) % 2;
    sprites::drawUi(sprites::rua("salvador"), 6, breath, static_cast<int>(left + 84), static_cast<int>(top + 62));
    if (rider) sprites::drawUi(sprites::craque(*rider, true, true), sprites::GARUPA, breath, static_cast<int>(left + 40), static_cast<int>(top + 64));
}

void Ride::flag(float u) {
    // Faixas inclinadas azul, branca e vermelha atravessando a tela.
    const float x = 700 - u * 2100;
    const Color c[] = {{28, 78, 176, 255}, {246, 246, 246, 255}, {206, 38, 46, 255}};
    for (int i = 0; i < 12; ++i) {
        const float a = x + i * 118;
        DrawTriangle({a + 120, 0}, {a, 360}, {a + 119, 360}, c[i % 3]);
        DrawTriangle({a + 120, 0}, {a + 119, 360}, {a + 239, 0}, c[i % 3]);
    }
}

void Ride::drawEnter() const {
    Camera2D cam{};
    cam.zoom = cfg::VIEW;
    BeginMode2D(cam);
    backdrop::draw(Backdrop::PELOURINHO, camX_, clock_, false);
    EndMode2D();
    // Anda até a porta, cada vez mais para o fundo, e as portas fecham.
    const float walk = smooth(t_ / 0.75f), door = (backdrop::LIFT_X - camX_) * cfg::VIEW;
    const float fromX = (heroX_ - camX_) * cfg::VIEW, fromY = LAND_Y + heroZ_ * cfg::VIEW, toY = LAND_Y - 76;
    const float shut = smooth((t_ - 0.75f) / 0.3f) * 28;
    if (t_ < 1.05f)
        sprites::drawUi(sprites::craque(look_, true, true), sprites::CORRIDA, static_cast<int>(t_ * 14) % 10,
                        static_cast<int>(fromX + (door - fromX) * walk), static_cast<int>(fromY + (toY - fromY) * walk));
    DrawRectangleRec({door - 28, toY - 78, shut, 80}, {150, 128, 84, 255});
    DrawRectangleRec({door + 28 - shut, toY - 78, shut, 80}, {150, 128, 84, 255});
}

void Ride::drawDown() const {
    const bool mounting = stage_ == Stage::Mount;
    const float u = mounting ? 1.0f : smooth(t_ / DOWN);
    DrawTexture(backdrop::texture("salvador/descida.png"), 0, static_cast<int>(std::round(-400 * u)), WHITE);
    // Torre passando depressa atrás da cabine.
    const Color wall{243, 226, 189, 255}, line{201, 169, 112, 255};
    const float bottom = 200 + (LAND_Y - 40 - 200) * u, foot = mounting ? LAND_Y - 40 : 360;
    DrawRectangleRec({SHAFT_X - 62, 0, 124, foot}, wall);
    for (int k = 0; k < 4; ++k) DrawRectangleRec({SHAFT_X - 58 + k * 36.0f, 0, 8, foot}, line);
    const float slide = std::fmod(u * 1500, 90.0f);
    for (int k = -1; k < 5; ++k)
        if (90 + k * 90 - slide < foot - 10) DrawRectangleRec({SHAFT_X - 62, 80 + k * 90 - slide, 124, 7}, {221, 198, 150, 255});
    DrawRectangleLinesEx({SHAFT_X - 63, -4, 126, foot + 4}, 2, {168, 138, 88, 255});
    // Cabine de vidro com o craque dentro.
    const float cy = std::round(bottom);
    DrawLineEx({SHAFT_X, 0}, {SHAFT_X, cy - 118}, 2, {60, 60, 70, 255});
    DrawRectangleRec({SHAFT_X - 48, cy - 118, 96, 122}, {92, 74, 48, 255});
    DrawRectangleRec({SHAFT_X - 43, cy - 100, 86, 100}, {255, 233, 178, 255});
    if (!mounting) sprites::drawUi(sprites::craque(look_, true, true), sprites::PARADO, static_cast<int>(clock_ * 7) % 6, static_cast<int>(SHAFT_X), static_cast<int>(cy - 1));
    const float open = mounting ? smooth(t_ / 0.4f) * 36 : 0;
    for (float s : {-1.0f, 1.0f}) {
        const float x = SHAFT_X + s * (21.5f + open * 0.6f) - (21.5f - open * 0.5f);
        DrawRectangleRec({x, cy - 100, 43 - open, 100}, Fade({170, 214, 232, 255}, 0.18f));
        DrawRectangleLinesEx({x, cy - 100, 43 - open, 100}, 2, {120, 96, 58, 255});
    }
    DrawRectangleRec({SHAFT_X - 44, cy - 115, 88, 12}, {24, 28, 38, 255});
    label(mounting ? "CIDADE BAIXA" : TextFormat("%d m", static_cast<int>(72 * (1 - u))), SHAFT_X, cy - 114, 10, {255, 190, 60, 255});

    if (u < 0.55f && !mounting) return;
    // Mototaxista esperando no ponto; o craque pula na garupa e eles saem.
    const float gone = mounting ? std::max(0.0f, t_ - 1.65f) : 0, bikeX = 420 + gone * gone * 520;
    const float down = mounting ? 0.0f : (1 - u) * 400, ground = LAND_Y + down;
    const bool aboard = mounting && t_ > 1.35f;
    drawBike(bikeX, ground, gone * 30, aboard ? &look_ : nullptr);
    if (!mounting) return;
    if (!aboard) {
        const float run = std::clamp((t_ - 0.3f) / 0.7f, 0.0f, 1.0f), hop = std::clamp((t_ - 1.0f) / 0.35f, 0.0f, 1.0f);
        const float x = SHAFT_X + (360 - SHAFT_X) * run + 73 * hop, y = LAND_Y - 40 * (1 - run) - 29 * hop - std::sin(hop * PI) * 30;
        const int row = hop > 0 ? sprites::PULO : run > 0 ? sprites::CORRIDA : sprites::PARADO;
        sprites::drawUi(sprites::craque(look_, true, true), row, row == sprites::PULO ? 1 : row == sprites::CORRIDA ? static_cast<int>(t_ * 14) % 10 : 0,
                        static_cast<int>(x), static_cast<int>(y));
    }
    if (t_ < 1.6f) {
        DrawRectangleRounded({bikeX + 70, ground - 142, 118, 24}, 0.5f, 6, RAYWHITE);
        DrawTriangle({bikeX + 84, ground - 120}, {bikeX + 78, ground - 108}, {bikeX + 98, ground - 120}, RAYWHITE);
        DrawText("Sobe aí, craque!", static_cast<int>(bikeX + 80), static_cast<int>(ground - 135), 10, {30, 30, 44, 255});
    }
}

void Ride::drawRoad() const {
    const float cam = std::round(road_ * cfg::VIEW);
    DrawTexture(backdrop::texture("rio/ceu.png"), 0, 0, WHITE);
    DrawTexture(backdrop::texture("salvador/longe.png"), static_cast<int>(-370 - cam * 0.03f), 0, WHITE);
    DrawTexture(backdrop::texture("salvador/baixa.png"), static_cast<int>(-cam), 0, WHITE);
    static const char* const WHO[] = {"pelo1", "pelo2", "pelo4", "capoeira2", "pelo3"};
    for (int i = 0; i < 11; ++i) {                          // gente na calçada
        const float x = 240 + i * 300.0f + clock_ * (i % 2 ? 22.0f : -22.0f) - road_;
        if (x > -40 && x < cfg::LOGICAL_W + 40) {
            Camera2D world{};
            world.zoom = cfg::VIEW;
            BeginMode2D(world);
            sprites::draw(sprites::rua(WHO[i % 5]), sprites::R_ANDAR, sprites::quadroPasso(clock_ * 22, sprites::PASSO_ANDAR, 8), {x, cfg::GROUND_Y - 32}, i % 2 ? 1 : -1);
            EndMode2D();
        }
    }
    auto drawItem = [&](const Item& i) {
        const float x = std::round((i.x - road_) * cfg::VIEW), y = std::round(LAND_Y + i.z * cfg::VIEW);
        if (x < -40 || x > 680) return;
        if (i.hole) {
            DrawEllipse(static_cast<int>(x), static_cast<int>(y), 21, 7, {150, 146, 156, 255});
            DrawEllipse(static_cast<int>(x), static_cast<int>(y + 1), 18, 5, {26, 24, 32, 255});
        } else if (!i.taken) {
            const Color c[] = {{240, 70, 60, 255}, {255, 210, 31, 255}, {47, 174, 90, 255}, {47, 134, 224, 255}};
            DrawEllipse(static_cast<int>(x), static_cast<int>(y), 8, 2, {12, 12, 40, 95});
            const float sway = std::sin(clock_ * 7 + i.x) * 3, top = y - 34 + std::sin(clock_ * 4 + i.x) * 2;
            const Color col = c[static_cast<int>(i.x / 26) % 4];
            DrawLineEx({x, top}, {x - 5 + sway, top + 22}, 5, col);
            DrawLineEx({x, top}, {x + 6 + sway, top + 20}, 5, ColorBrightness(col, 0.25f));
            DrawCircleV({x, top}, 5, col);
            DrawCircleV({x, top}, 2, RAYWHITE);
        }
    };
    for (const Item& i : items_) if (i.hole || i.z <= z_) drawItem(i);
    const float jolt = bump_ > 0 ? std::sin(bump_ / 0.5f * PI) * 12 : std::fabs(std::sin(road_ * 0.12f)) * 1.5f;
    const float by = LAND_Y + z_ * cfg::VIEW, enter = stage_ == Stage::Road ? 1 - smooth(t_ / 0.9f) : 0;
    const float bx = BIKE_X * cfg::VIEW - enter * 380;
    for (int k = 1; k < 5; ++k) DrawCircleV({bx - 34 - k * 11 - std::fmod(clock_ * 30, 11.0f), by - 16 - k * 2.0f}, 2.0f + k, Fade(LIGHTGRAY, 0.42f - k * 0.08f));
    drawBike(bx, by - jolt, road_ * 0.09f, &look_);
    for (const Item& i : items_) if (!i.hole && i.z > z_) drawItem(i);
    if (bump_ > 0) label("OPA! -2", bx + 60, by - 150, 20, ORANGE);

    DrawRectangle(7, 7, 150, 20, {16, 22, 48, 235});
    DrawRectangleLines(7, 7, 150, 20, pop_ > 0 ? YELLOW : RAYWHITE);
    DrawText(TextFormat("FITINHAS  %d/%d", got_, total_), 15, 12, 10, lifeBonus() ? LIME : RAYWHITE);
    if (stage_ == Stage::Road && t_ < 4.5f) {
        DrawRectangle(140, 40, 360, 18, {16, 22, 48, 220});
        label(TextFormat("W/S: pedir para o piloto desviar    %d fitinhas = +1 vida", goal()), 320, 44, 10, RAYWHITE);
    }
}

void Ride::draw() const {
    if (stage_ == Stage::Enter) drawEnter();
    else if (stage_ == Stage::Down || stage_ == Stage::Mount) drawDown();
    else drawRoad();
    if (stage_ == Stage::Flag || stage_ == Stage::Done) flag(std::min(0.5f, t_ / FLAG * 0.5f));
}
