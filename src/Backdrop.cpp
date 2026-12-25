#include "Backdrop.h"
#include <algorithm>
#include <cmath>
#include <map>
#include <string>
#include "Sprites.h"

namespace {
constexpr float SCALE = 1.0f / cfg::VIEW;
constexpr float STATION_PX = 5690.0f;      // centro do bondinho em mundo.png
constexpr float LAND_Y = cfg::GROUND_Y * cfg::VIEW;

std::map<std::string, Texture2D> cache;

Texture2D tex(const char* file) {
    const auto it = cache.find(file);
    if (it != cache.end()) return it->second;
    const Texture2D t = sprites::ready() ? LoadTexture(sprites::assetPath(file).c_str()) : Texture2D{};
    cache[file] = t;
    return t;
}

float smooth(float u) { u = std::clamp(u, 0.0f, 1.0f); return u * u * (3 - 2 * u); }

// Cola uma imagem com o canto em pixels de tela, dentro da câmera em unidades.
void layer(const char* file, float px, float py) {
    const Texture2D t = tex(file);
    DrawTexturePro(t, {0, 0, static_cast<float>(t.width), static_cast<float>(t.height)},
                   {std::round(px) * SCALE, std::round(py) * SCALE, t.width * SCALE, t.height * SCALE}, {0, 0}, 0, WHITE);
}
void screenLayer(const char* file, float px, float py) {
    DrawTexture(tex(file), static_cast<int>(std::round(px)), static_cast<int>(std::round(py)), WHITE);
}

// Número fixo entre 0 e 1 para cada índice: enfeites sempre no mesmo lugar.
float seeded(int i) { const float v = std::sin(i * 127.1f + 3.7f) * 43758.547f; return v - std::floor(v); }

// Vendedores de Copacabana: poucos, cada um no seu trecho (linha de rio_povo.png).
struct Walker { float x, range, speed; int row; };
const Walker WALKERS[] = {{1450, 150, 24, 0}, {2240, 150, 23, 4}, {2860, 130, 13, 10}, {3390, 130, 19, 7}};
float walkerPhase(const Walker& w, float time) { return std::fmod(time * w.speed / w.range + seeded(w.row) * 2, 2.0f); }

void rio(float camX, float time) {
    const float cx = camX * cfg::VIEW, cy = backdrop::camY(Backdrop::RIO, camX) * cfg::VIEW;
    layer("rio/ceu.png", 0, 0);
    const float beach = 1340 * cfg::VIEW; // na praia comprida o horizonte anda mais devagar
    const float fx = -(std::min(cx, beach) * 0.12f + std::max(0.0f, cx - beach) * 0.07f), fy = -cy * 0.10f;
    layer("rio/longe.png", fx, fy);
    for (int i = 0; i < 46; ++i) // brilho do mar
        if (std::sin(time * 3 + i * 1.7f) > 0.2f)
            DrawRectangleRec({(400 + seeded(i) * 730 + fx) * SCALE, std::round(188 + seeded(i + 60) * 40 + fy) * SCALE,
                              (3 + seeded(i + 120) * 7) * SCALE, SCALE}, {226, 248, 253, 255});
    layer("rio/mundo.png", -cx, -cy);
    for (int i = 0; i < backdrop::strollers(); ++i) {
        const Walker& w = WALKERS[i];
        const float x = backdrop::strollerX(i, time);
        if (x < camX - 50 || x > camX + cfg::LOGICAL_W + 50) continue;
        const float y = cfg::GROUND_Y + backdrop::STROLL_Z + backdrop::terrain(Backdrop::RIO, x) - cy * SCALE;
        DrawEllipse(static_cast<int>(x - camX), static_cast<int>(y), 12, 3, {12, 12, 40, 70});
        sprites::draw(sprites::rua("rio_povo"), w.row, sprites::quadroPasso(time * w.speed, sprites::PASSO_ANDAR, 8), {x - camX, y},
                      walkerPhase(w, time) > 1 ? -1 : 1, false, sprites::PLATEIA);
    }
}

// ------------------------------------------------------------- Pelourinho
constexpr int BERIMBAU = 0, PALMAS = 1, TAMBOR = 2, BAIANA = 3, TURISTA = 4, PANDEIRO = 5; // linhas de salvador.png

struct Extra { float x, dz; int row; float fps; int facing; };
constexpr float RX = backdrop::RODA_X, BX = backdrop::BATUQUE_X;
const Extra EXTRAS[] = {
    {BX - 45, -40, TAMBOR, 6.7f, 1}, {BX - 14, -44, TAMBOR, 6.7f, 1}, {BX + 17, -44, TAMBOR, 6.7f, -1}, {BX + 48, -40, TAMBOR, 6.7f, -1},
    {BX + 86, -38, PALMAS, 3.3f, -1}, {192, -40, BAIANA, 3, 1}, {2470, -40, BAIANA, 3, 1}, {2676, -40, BAIANA, 3, 1},
    {1545, -38, TURISTA, 1.2f, 1}, {2868, -38, TURISTA, 1.1f, 1}, {3128, -40, TURISTA, 0.9f, -1}, {470, -38, TURISTA, 1, -1},
    // roda: berimbaus e pandeiro no meio, palmas em volta
    {RX - 136, -42, PALMAS, 6.7f, 1}, {RX - 112, -47, PALMAS, 6.7f, 1}, {RX - 86, -51, BERIMBAU, 6.7f, 1}, {RX - 60, -53, BERIMBAU, 3.3f, 1},
    {RX + 60, -53, PANDEIRO, 6.7f, -1}, {RX + 86, -51, TAMBOR, 6.7f, -1}, {RX + 112, -47, PALMAS, 6.7f, -1}, {RX + 136, -42, PALMAS, 6.7f, -1}};

// Jogo de capoeira em ciclo: ginga, meia-lua de um, esquiva do outro, e os dois trocam de lado de aú.
void roda(float time, float camX, float camY) {
    const float cycle = 4.4f, t = std::fmod(time, cycle);
    const int turn = static_cast<int>(time / cycle) % 2;
    const float swap = smooth((t - 3.2f) / 1.2f);
    for (int who = 0; who < 2; ++who) {
        const float side = (who == 0) == (turn == 0) ? -1.0f : 1.0f;   // de que lado começou o ciclo
        const bool kicks = (who == turn) ? t > 1.2f && t < 1.9f : t > 2.3f && t < 3.0f;
        const bool dodges = (who == turn) ? t > 2.3f && t < 3.0f : t > 1.2f && t < 1.9f;
        const float kickT = t - ((who == turn) ? 1.2f : 2.3f);
        float x = RX + side * (31 - 62 * swap) + (dodges ? side * 9 : 0);
        int row = sprites::R_GINGA, col = static_cast<int>(time * 7 + who * 4) % 8;
        if (swap > 0 && swap < 1) { row = sprites::R_AU; col = static_cast<int>(swap * 7.9f); }
        else if (kicks) { row = sprites::R_MEIALUA; col = std::min(7, static_cast<int>(kickT * 11.4f)); }
        else x += std::sin(time * 5.5f + who * 3) * 4;
        const int facing = side < 0 ? 1 : -1;
        const float y = cfg::GROUND_Y - (who ? 29 : 34) + backdrop::terrain(Backdrop::PELOURINHO, x) - camY;
        DrawEllipse(static_cast<int>(x - camX), static_cast<int>(y), 14, 3, {12, 12, 40, 95});
        sprites::draw(sprites::rua(who ? "capoeira2" : "capoeira1"), row, col, {x - camX, y}, facing);
    }
}

void pelourinho(float camX, float time) {
    const float cy = backdrop::camY(Backdrop::PELOURINHO, camX), cx = camX * cfg::VIEW;
    layer("rio/ceu.png", 0, 0);
    layer("salvador/longe.png", -cx * 0.12f, -cy * cfg::VIEW * 0.10f);
    layer("salvador/mundo.png", -cx, -cy * cfg::VIEW - 133);
    auto visible = [&](float x) { return x > camX - 50 && x < camX + cfg::LOGICAL_W + 50; };
    static const char* const WHO[] = {"pelo2", "pelo4", "capoeira3", "pelo1", "pelo3"};
    for (int i = 0; i < 10; ++i) {          // moradores e visitantes passeando
        const float range = 130, speed = 17 + seeded(i + 3) * 10, phase = std::fmod(time * speed / range + seeded(i) * 2, 2.0f);
        const bool back = phase > 1;
        const float x = 330 + i * 290.0f + range * (back ? 2 - phase : phase);
        if (!visible(x) || std::fabs(x - RX) < 165 || std::fabs(x - BX) < 100) continue;
        const float y = cfg::GROUND_Y - 34 - i % 3 * 5 + backdrop::terrain(Backdrop::PELOURINHO, x) - cy;
        sprites::draw(sprites::rua(WHO[i % 5]), sprites::R_ANDAR, sprites::quadroPasso(time * speed, sprites::PASSO_ANDAR, 8), {x - camX, y}, back ? -1 : 1);
    }
    for (const Extra& e : EXTRAS)
        if (visible(e.x)) {
            const float y = cfg::GROUND_Y + e.dz + backdrop::terrain(Backdrop::PELOURINHO, e.x) - cy;
            DrawEllipse(static_cast<int>(e.x - camX), static_cast<int>(y), 13, 3, {12, 12, 40, 80});
            sprites::draw(sprites::rua("salvador"), e.row, static_cast<int>(time * e.fps + e.x) % 4, {e.x - camX, y}, e.facing);
        }
    if (visible(RX - 40) || visible(RX + 40)) roda(time, camX, cy);
}

void stadium(const char* file, float camX, float time, bool hype) {
    const float cx = camX * cfg::VIEW;
    layer("rio/ceu.png", 0, 0);
    layer(file, -cx, 0);
    const int flashes = hype ? 70 : 22;   // fotos na arquibancada
    for (int i = 0; i < flashes; ++i) {
        const int beat = static_cast<int>(time * (hype ? 7 : 3) + seeded(i) * 9);
        if (seeded(beat * 31 + i) > 0.35f) continue;
        const float x = seeded(beat * 17 + i * 5) * 640, y = 118 + seeded(beat * 13 + i * 3) * 100;
        if (y > 156 && y < 184) continue; // camarotes
        DrawRectangleRec({x * SCALE, y * SCALE, 2 * SCALE, 2 * SCALE}, WHITE);
    }
}

void clouds(float u) { screenLayer("rio/nuvens.png", 640 - u * 2340, 0); }
} // namespace

namespace backdrop {
Texture2D texture(const char* file) { return tex(file); }

int strollers() { return static_cast<int>(sizeof(WALKERS) / sizeof(WALKERS[0])); }
float strollerX(int i, float time) {
    const float p = walkerPhase(WALKERS[i], time);
    return WALKERS[i].x + WALKERS[i].range * (p > 1 ? 2 - p : p);
}

float terrain(Backdrop b, float x) {
    if (b == Backdrop::RIO) return 125.0f * smooth((x - 750.0f) / 550.0f);          // desce para a praia
    if (b == Backdrop::PELOURINHO) return -80.0f * smooth((x - 750.0f) / 600.0f);   // sobe para as praças
    return 0.0f;
}

float camY(Backdrop b, float camX) {
    const float low = b == Backdrop::PELOURINHO ? 40.0f : 440.0f; // lado mais baixo da tela: ninguém sai por baixo
    return std::round(terrain(b, camX + low) * cfg::VIEW) / cfg::VIEW;
}

void draw(Backdrop b, float camX, float time, bool hype) {
    if (b == Backdrop::RIO) rio(camX, time);
    else if (b == Backdrop::PELOURINHO) pelourinho(camX, time);
    else if (b == Backdrop::MARACANA) stadium("rio/maracana.png", camX, time, hype);
    else if (b == Backdrop::FONTE_NOVA) stadium("salvador/fonte.png", camX, time, hype);
}

void cable(float x, float y, const Look* rider) {
    DrawLineEx({0, y - 104}, {x, y - 84}, 2, {44, 51, 64, 255});
    DrawLineEx({x, y - 84}, {640, y - 60}, 2, {44, 51, 64, 255});
    const float left = std::round(x - 83), top = std::round(y - 88);
    screenLayer("rio/bond.png", left, top);
    if (!rider) return;
    // O craque na janela: só a cabeça, recortada da própria folha.
    DrawTextureRec(sprites::craque(*rider, true, true), {40, 22, 48, 38}, {left + 58, top + 59}, WHITE);
}

void waiting(float camX, float time) {
    const float x = STATION_PX - std::round(camX * cfg::VIEW);
    if (x < cfg::SCREEN_W + 90) cable(x, LAND_Y - 92 + std::sin(time * 2) * 1.5f, nullptr);
}

void travel(float t, float heroX, float heroZ, float camX, const Look& look) {
    constexpr float LIFT = 0.45f, CLOUD = 2.0f, DOWN = 6.8f, LAND = 8.3f; // embarca, sobe, voa, desce, pula
    const float sway = std::sin(t * 2) * 1.5f;
    const Look* rider = t >= LIFT && t < LAND ? &look : nullptr;
    if (t < CLOUD) {
        Camera2D cam{};
        cam.zoom = cfg::VIEW;
        BeginMode2D(cam);
        draw(Backdrop::RIO, camX, t, false);
        EndMode2D();
        const float up = smooth((t - LIFT) / 1.5f), x = STATION_PX - std::round(camX * cfg::VIEW), y = LAND_Y - 92;
        cable(x + up * 20, y - up * 130 + sway, rider);
        if (t < LIFT) {
            const float s = smooth(t / LIFT), hx = (heroX - camX) * cfg::VIEW, hy = LAND_Y + heroZ * cfg::VIEW;
            sprites::drawUi(sprites::craque(look, true, true), sprites::PULO, 1, static_cast<int>(hx + (x - hx) * s),
                            static_cast<int>(hy + (LAND_Y - 24 - hy) * s - std::sin(s * PI) * 42));
        }
        if (t > CLOUD - 0.4f) clouds((t - CLOUD + 0.4f) / 0.8f);
        return;
    }
    const float fly = smooth((t - CLOUD) / (DOWN - CLOUD)), d = smooth((t - DOWN) / (LAND - DOWN));
    const float pan = smooth((t - CLOUD) / (LAND - CLOUD));
    screenLayer("rio/ceu.png", 0, 0);
    if (d < 1) screenLayer("rio/cidade.png", -95 - pan * 875, -4 - fly * fly * 60 - d * 500);
    if (d > 0) screenLayer("rio/maracana.png", 0, (1 - d) * 372);
    const float x = 470 - 150 * fly - 150 * d, y = 200 + sway * d + sway;
    cable(x, y, rider);
    if (t < CLOUD + 0.4f) clouds(0.5f + (t - CLOUD) / 0.8f);
    if (t >= LAND) {
        const float v = std::min(1.0f, (t - LAND) / (TRAVEL_TIME - LAND));
        sprites::drawUi(sprites::craque(look, false, true), sprites::PULO, v < 0.6f ? 1 : 2,
                        static_cast<int>(170 + (LANDING_X * cfg::VIEW - 170) * v),
                        static_cast<int>(215 + (LAND_Y - 215) * v * v - std::sin(v * PI) * 26));
    }
}

void map() { screenLayer("mapa.png", 0, 0); }

void unload() {
    for (auto& t : cache) if (t.second.id) UnloadTexture(t.second);
    cache.clear();
}
} // namespace backdrop
