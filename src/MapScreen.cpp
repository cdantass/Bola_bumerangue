// Mapa da turnê: cidades do Brasil, transporte típico, chefe, medalha e recorde.
#include <cmath>
#include "Backdrop.h"
#include "Game.h"
#include "Sprites.h"

namespace {
constexpr Color PANEL{14, 20, 44, 238}, SOFT{150, 176, 214, 255}, OURO{255, 208, 40, 255};
const Color MEDALS[] = {{58, 66, 98, 255}, {205, 127, 50, 255}, {200, 208, 220, 255}, OURO};

void centeredAt(const char* s, int x, int y, int size, Color c) {
    x -= MeasureText(s, size) / 2;
    DrawText(s, x + 1, y + 1, size, BLACK);
    DrawText(s, x, y, size, c);
}

void medal(int x, int y, int r, Medal m) {
    const Color c = MEDALS[static_cast<int>(m)];
    if (m != Medal::Nenhuma) {
        DrawTriangle({x - r * 0.8f, y - r * 2.0f}, {static_cast<float>(x), static_cast<float>(y)}, {x - r * 0.1f, y - r * 2.0f}, {220, 50, 60, 255});
        DrawTriangle({x + r * 0.1f, y - r * 2.0f}, {static_cast<float>(x), static_cast<float>(y)}, {x + r * 0.8f, y - r * 2.0f}, {40, 100, 210, 255});
    }
    DrawCircle(x, y, static_cast<float>(r), ColorBrightness(c, -0.35f));
    DrawCircle(x, y, r - 2.0f, c);
}

void wheel(float x, float y, float r) { DrawCircleV({x, y}, r, {24, 24, 30, 255}); DrawCircleV({x, y}, r * 0.45f, LIGHTGRAY); }

// Ícones do transporte típico, desenhados em torno de (x, y).
void rideIcon(Transport t, float x, float y) {
    const Color ink{24, 24, 34, 255}, glass{150, 212, 238, 255};
    if (t == Transport::BONDINHO) {
        DrawLineEx({x - 46, y - 30}, {x + 46, y - 22}, 2, SOFT);
        DrawRectangleRec({x - 2, y - 27, 4, 12}, ink);
        DrawRectangleRounded({x - 30, y - 16, 60, 34}, 0.4f, 6, ink);
        DrawRectangleRounded({x - 28, y - 14, 56, 30}, 0.4f, 6, {226, 230, 236, 255});
        for (int i = 0; i < 3; ++i) DrawRectangleRec({x - 23 + i * 16, y - 9, 14, 11}, glass);
        DrawRectangleRec({x - 27, y + 6, 54, 3}, OURO);
    } else if (t == Transport::ONIBUS) {
        DrawRectangleRec({x - 40, y - 18, 80, 34}, ink);
        DrawRectangleRec({x - 38, y - 16, 76, 30}, {214, 44, 52, 255});
        for (int i = 0; i < 4; ++i) DrawRectangleRec({x - 34 + i * 14, y - 12, 12, 11}, glass);
        DrawRectangleRec({x + 24, y - 12, 11, 24}, glass);
        DrawRectangleRec({x - 38, y + 4, 60, 3}, RAYWHITE);
        wheel(x - 22, y + 16, 7);
        wheel(x + 18, y + 16, 7);
    } else {
        wheel(x - 22, y + 12, 9);
        wheel(x + 24, y + 12, 9);
        DrawLineEx({x - 22, y + 12}, {x + 4, y + 8}, 5, ink);
        DrawLineEx({x + 24, y + 12}, {x + 14, y - 14}, 4, SOFT);
        DrawLineEx({x + 8, y - 16}, {x + 18, y - 14}, 3, ink);
        DrawEllipse(static_cast<int>(x + 3), static_cast<int>(y - 2), 13, 7, {245, 180, 20, 255});
        DrawRectangleRounded({x - 28, y - 8, 24, 6}, 0.8f, 4, ink);
    }
}
} // namespace

void Game::drawMap() const {
    backdrop::map();
    const auto& all = cities();
    const City& sel = all[city_];
    centeredAt("TURNÊ PELO BRASIL", 128, 12, 20, YELLOW);

    for (int i = 0; i < static_cast<int>(all.size()); ++i) {
        const City& c = all[i];
        const int x = static_cast<int>(c.pin.x), y = static_cast<int>(c.pin.y);
        const bool on = i == city_;
        if (on) {
            const float beat = std::fmod(clock_ * 1.3f, 1.0f);
            DrawCircleLines(x, y, 11 + beat * 12, Fade(YELLOW, 1 - beat));
            DrawCircle(x, y, 14, YELLOW);
        }
        DrawCircle(x, y, 12, {14, 20, 44, 255});
        DrawCircle(x, y, 10, c.open() ? Color{30, 150, 90, 255} : Color{84, 90, 112, 255});
        if (c.open()) { // troféu
            const Color cup = progress_.medal(i) == Medal::Nenhuma ? RAYWHITE : MEDALS[static_cast<int>(progress_.medal(i))];
            DrawRectangle(x - 4, y - 6, 8, 6, cup);
            DrawRectangle(x - 6, y - 5, 12, 2, cup);
            DrawRectangle(x - 1, y, 2, 4, cup);
            DrawRectangle(x - 4, y + 4, 8, 2, cup);
        } else {        // cadeado
            DrawRectangle(x - 5, y - 1, 10, 7, RAYWHITE);
            DrawRectangleLinesEx({x - 4.0f, y - 7.0f, 8, 8}, 2, RAYWHITE);
        }
        const int w = MeasureText(c.name, 10);
        const int tx = c.labelLeft ? x - w - 28 : x + 18; // rótulo sem cobrir a cidade vizinha
        DrawRectangle(tx, y - 8, w + 10, 16, on ? YELLOW : PANEL);
        DrawText(c.name, tx + 5, y - 4, 10, on ? Color{20, 24, 44, 255} : RAYWHITE);
    }

    // Você está aqui: balão com o rosto do craque em cima da cidade.
    const float bx = sel.pin.x, by = sel.pin.y - 22 + std::round(std::sin(clock_ * 4) * 2);
    DrawTriangle({bx - 8, by - 6}, {bx, by + 4}, {bx + 8, by - 6}, YELLOW);
    DrawRectangleRounded({bx - 29, by - 52, 58, 48}, 0.3f, 6, YELLOW);
    DrawRectangleRounded({bx - 26, by - 49, 52, 42}, 0.3f, 6, {30, 128, 98, 255});
    DrawTextureRec(sprites::craque(player_.look(), true, true), {40, 22, 48, 38}, {std::round(bx - 26), by - 45}, WHITE);

    const int px = 404, pw = 224, mid = px + pw / 2;
    DrawRectangle(px, 12, pw, 306, PANEL);
    DrawRectangleLines(px, 12, pw, 306, SOFT);
    DrawRectangle(px, 12, pw, 34, sel.open() ? Color{24, 120, 76, 255} : Color{62, 68, 92, 255});
    centeredAt(sel.name, mid, 19, 20, RAYWHITE);
    rideIcon(sel.transport, static_cast<float>(mid), 88);
    centeredAt(sel.ride, mid, 118, 10, RAYWHITE);
    auto row = [&](const char* label, const char* value, int y) {
        DrawText(label, px + 14, y, 10, SOFT);
        DrawText(value, px + 78, y, 10, RAYWHITE);
    };
    row("ESTÁDIO", sel.stadium, 146);
    row("CHEFÃO", sel.boss, 162);
    if (sel.open()) {
        DrawRectangle(px + 12, 182, pw - 24, 1, SOFT);
        const char* rules[] = {TextFormat("até %d", Progress::GOLD_HITS), TextFormat("até %d", Progress::SILVER_HITS), "terminar"};
        for (int i = 0; i < 3; ++i) {
            const Medal m = static_cast<Medal>(3 - i);
            medal(px + 40 + i * 72, 214, 11, progress_.medal(city_) >= m ? m : Medal::Nenhuma);
            centeredAt(i == 0 ? "OURO" : i == 1 ? "PRATA" : "BRONZE", px + 40 + i * 72, 230, 10, MEDALS[3 - i]);
            centeredAt(rules[i], px + 40 + i * 72, 243, 10, SOFT);
        }
        centeredAt("(danos sofridos na cidade)", mid, 257, 10, SOFT);
        centeredAt(TextFormat("RECORDE  %06d", progress_.record(city_)), mid, 276, 10, OURO);
        if (static_cast<int>(clock_ * 2) % 2 == 0) centeredAt("ENTER para jogar", mid, 296, 10, LIME);
    } else {
        centeredAt("EM BREVE", mid, 212, 20, OURO);
        centeredAt("Comece pelo Rio de Janeiro", mid, 244, 10, SOFT);
    }

    DrawRectangle(0, 334, cfg::SCREEN_W, 26, PANEL);
    DrawText("Setas: escolher cidade    ENTER: jogar    ESC: trocar craque", 14, 342, 10, SOFT);
    int won = 0;
    for (int i = 0; i < static_cast<int>(all.size()); ++i) won += progress_.medal(i) != Medal::Nenhuma;
    const char* total = TextFormat("CIDADES CONQUISTADAS  %d/%d", won, static_cast<int>(all.size()));
    DrawText(total, cfg::SCREEN_W - 14 - MeasureText(total, 10), 342, 10, OURO);
}

// Resultado da cidade: medalha conquistada e volta ao mapa.
void Game::drawCityResult() const {
    const int mid = cfg::SCREEN_W / 2;
    centeredAt(theme().goalText, mid, 48, 40, YELLOW);
    centeredAt(TextFormat("%s conquistado!", cities()[city_].name), mid, 100, 20, RAYWHITE);
    const Medal m = Progress::medalFor(hitsTaken_);
    medal(mid, 178, 24, m);
    centeredAt(m == Medal::Ouro ? "MEDALHA DE OURO" : m == Medal::Prata ? "MEDALHA DE PRATA" : "MEDALHA DE BRONZE", mid, 212, 20, MEDALS[static_cast<int>(m)]);
    centeredAt(TextFormat("Danos: %d     Pontos: %d     Melhor combo: %d", hitsTaken_, combo_.score, combo_.best), mid, 244, 10, RAYWHITE);
    if (newRecord_) centeredAt("NOVO RECORDE!", mid, 262, 10, OURO);
    centeredAt("ENTER: voltar ao mapa      R: jogar de novo", mid, 296, 10, LIME);
}
