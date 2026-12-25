#include "Scenery.h"
#include <cmath>

namespace scenery {
namespace {
constexpr int W = cfg::LOGICAL_W, H = cfg::LOGICAL_H;
const Color PARTY[] = {{230, 60, 60, 255}, {250, 210, 40, 255}, {60, 190, 90, 255},
                       {50, 140, 230, 255}, {240, 130, 40, 255}, {200, 80, 190, 255}};

int hash(int i) { return static_cast<int>((static_cast<unsigned>(i) * 2654435761u) >> 16); }

// Chama fn(índice, x na tela) para elementos repetidos com parallax.
template <class F> void repeat(float camX, float factor, float spacing, F fn) {
    const float off = camX * factor;
    for (int i = static_cast<int>(off / spacing) - 1; i * spacing - off < W + spacing; ++i) fn(i, i * spacing - off);
}

void rect(float x, float y, float w, float h, Color c) { DrawRectangleRec({x, y, w, h}, c); }

void clouds(float camX, float time, Color c) {
    repeat(camX + time * 40, 0.12f, 130, [&](int i, float x) {
        const float y = 40 + hash(i) % 35;
        DrawEllipse(static_cast<int>(x), static_cast<int>(y), 28, 8, c);
        DrawEllipse(static_cast<int>(x + 14), static_cast<int>(y - 6), 18, 8, c);
    });
}

void crowd(const StagePalette& p, float camX, float time, bool hype, bool stripes) {
    rect(0, 112, W, 78, p.midLayer);
    repeat(camX, 0.4f, 12, [&](int i, float sx) {
        for (int row = 0; row < 4; ++row) {
            const float x = sx + (row % 2) * 6;
            const float jump = hype ? std::fabs(std::sin(time * 9 + i)) * 4 : std::fabs(std::sin(time * 2 + i + row)) * 1.2f;
            const float y = 128.0f + row * 15 - jump;
            const Color shirt = stripes ? (((i / 2) % 2) ? RAYWHITE : Color{110, 190, 240, 255})
                                        : PARTY[std::abs(hash(i * 7 + row)) % 6];
            rect(x - 3, y, 7, 6, shirt);
            DrawCircleV({x, y - 3}, 3, {200, 150, 115, 255});
            if (hype && (i + row) % 2 == 0) { // braços para cima
                rect(x - 5, y - 6, 2, 8, shirt);
                rect(x + 4, y - 6, 2, 8, shirt);
            }
        }
    });
}

void floodlights(float camX, float spacing, float beam) {
    repeat(camX, 0.6f, spacing, [&](int, float x) {
        DrawTriangle({x + 2, 40}, {x - 45, 190}, {x + 50, 190}, Fade({255, 250, 220, 255}, beam));
        rect(x, 40, 4, 122, GRAY);
        rect(x - 12, 32, 28, 11, LIGHTGRAY);
        for (int k = 0; k < 4; ++k) DrawCircleV({x - 8 + k * 7.0f, 37}, 2, {255, 255, 230, 255});
    });
}

void fenceAndBoards(float camX, const char* const* ads, int n) {
    repeat(camX, 0.8f, 10, [&](int, float x) { DrawLineV({x, 165}, {x + 10, 178}, Fade(LIGHTGRAY, 0.4f)); DrawLineV({x + 10, 165}, {x, 178}, Fade(LIGHTGRAY, 0.4f)); });
    rect(0, 164, W, 2, DARKGRAY);
    repeat(camX, 0.85f, 120, [&](int i, float x) {
        rect(x, 178, 116, 13, PARTY[std::abs(hash(i)) % 6]);
        const char* t = ads[((i % n) + n) % n];
        DrawText(t, static_cast<int>(x) + 58 - MeasureText(t, 10) / 2, 180, 10, WHITE);
    });
}

void pitch(const StagePalette& p, float camX) {
    rect(0, 190, W, H - 190, p.ground);
    repeat(camX, 1.0f, 60, [&](int i, float x) {
        if (i % 2 == 0) rect(x, 190, 60, 80, p.groundAlt);
        for (int k = 0; k < 6; ++k) rect(x + std::abs(hash(i * 9 + k)) % 58, 196.0f + std::abs(hash(i + k * 31)) % 70, 1, 3, Fade(BLACK, 0.18f));
    });
    rect(0, cfg::GROUND_Y, W, 2, Fade(RAYWHITE, 0.85f));
    repeat(camX, 1.0f, 480, [&](int, float x) { // meio de campo e área
        rect(x + 240, 196, 2, H - 196, Fade(RAYWHITE, 0.7f));
        DrawEllipseLines(static_cast<int>(x + 241), 244, 46, 15, Fade(RAYWHITE, 0.7f));
        DrawRectangleLines(static_cast<int>(x + 410), 216, 100, 46, Fade(RAYWHITE, 0.6f));
    });
}

void pavement(const StagePalette& p, float camX) {
    rect(0, 190, W, H - 190, p.ground);
    rect(0, 190, W, 4, p.groundAlt);
    repeat(camX, 1.0f, 32, [&](int i, float x) {
        for (int r = 0; r < 4; ++r) rect(x + (r % 2) * 16, 200.0f + r * 18, 30, 15, Fade(p.groundAlt, (i + r) % 3 ? 0.5f : 0.9f));
    });
}

void houses(float camX, float factor, float baseY, float spacing, bool stacked, const Color* colors, int n) {
    repeat(camX, factor, spacing, [&](int i, float x) {
        const int floors = stacked ? 1 + std::abs(hash(i)) % 3 : 1;
        for (int f = 0; f < floors; ++f) {
            const float w = spacing - 4 - f * 6, h = stacked ? 30.0f : 62.0f + std::abs(hash(i + 3)) % 30;
            const float y = baseY - (f + 1) * h;
            const float hx = x + (std::abs(hash(i + f)) % 7);
            rect(hx, y, w, h, colors[std::abs(hash(i * 5 + f)) % n]);
            rect(hx, y, w, 3, Fade(BLACK, 0.3f));
            for (float wx = hx + 7; wx + 9 < hx + w; wx += 17) {
                rect(wx, y + 9, 9, 11, {255, 235, 170, 255});
                rect(wx + 4, y + 9, 1, 11, DARKBROWN);
            }
        }
    });
}

void buntings(float camX, float time) {
    repeat(camX, 0.7f, 14, [&](int i, float x) {
        const float y = 62 + std::fabs(std::sin((i % 12) / 12.0f * PI)) * 14 + std::sin(time * 3 + i) * 1.5f;
        DrawLineV({x, y}, {x + 14, y}, DARKGRAY);
        DrawTriangle({x + 2, y}, {x + 7, y + 10}, {x + 12, y}, PARTY[std::abs(i) % 6]);
    });
}
} // namespace

void draw(Scenery s, const StagePalette& p, float camX, float time, bool hype) {
    DrawRectangleGradientV(0, 0, W, 192, p.skyTop, p.skyBottom);
    static const char* BR[] = {"GUARANÁ TUPÃ", "PADARIA DO ZÉ", "CHINELOS DO TONHO"};
    static const char* EU[] = {"FISH & CHIPS FC", "UMBRELLA CO.", "ROYAL TEA"};
    static const char* LE[] = {"TRATORES VOLGA", "KVAS GELADO", "BETERRABA S.A."};
    static const char* AR[] = {"ALFAJOR LOCO", "MATE TOTAL", "ASADO 24H"};

    switch (s) {
    case Scenery::VARZEA: {
        clouds(camX, time, Fade(WHITE, 0.8f));
        repeat(camX, 0.2f, 55, [&](int i, float x) { DrawCircleV({x, 158.0f - std::abs(hash(i)) % 18}, 30, p.farLayer); });
        const Color c[] = {{230, 190, 120, 255}, {p.midLayer}, {150, 190, 200, 255}};
        houses(camX, 0.4f, 182, 70, false, c, 3);
        buntings(camX, time);
        repeat(camX, 0.55f, 17, [&](int i, float x) { // alguns torcedores na beira do campo
            if (std::abs(hash(i)) % 3) return;
            const float y = 172 - (hype ? std::fabs(std::sin(time * 9 + i)) * 5 : 0);
            rect(x - 4, y, 8, 12, PARTY[std::abs(i) % 6]);
            DrawCircleV({x, y - 4}, 4, {170, 115, 80, 255});
        });
        fenceAndBoards(camX, BR, 3);
        pitch(p, camX);
        repeat(camX, 1.0f, 70, [&](int i, float x) { DrawEllipse(static_cast<int>(x), 246 + std::abs(hash(i)) % 18, 22, 6, p.groundAlt); });
        break;
    }
    case Scenery::FAVELA: {
        clouds(camX, time, Fade(WHITE, 0.8f));
        DrawCircle(static_cast<int>(330 - camX * 0.03f), 190, 130, p.farLayer);
        const Color c[] = {{235, 110, 90, 255}, {250, 200, 80, 255}, {90, 170, 200, 255}, {140, 200, 120, 255}, {190, 110, 80, 255}, {220, 140, 190, 255}};
        houses(camX, 0.25f, 165, 42, true, c, 6);
        houses(camX, 0.6f, 190, 74, true, c, 6);
        repeat(camX, 0.3f, 110, [&](int i, float x) { // pipas
            const float y = 45 + std::abs(hash(i)) % 30 + std::sin(time * 2 + i) * 5;
            DrawTriangle({x, y - 8}, {x - 6, y}, {x + 6, y}, PARTY[std::abs(i) % 6]);
            DrawTriangle({x - 6, y}, {x, y + 8}, {x + 6, y}, PARTY[std::abs(i + 2) % 6]);
            DrawLineV({x, y + 8}, {x + 12, y + 45}, Fade(WHITE, 0.6f));
        });
        pavement(p, camX);
        repeat(camX, 1.0f, 300, [&](int, float x) { for (int k = 0; k < 5; ++k) rect(x + k * 9, 232.0f + k * 7, 70, 7, k % 2 ? Color{150, 140, 130, 255} : Color{120, 110, 105, 255}); });
        break;
    }
    case Scenery::ORLA: {
        clouds(camX, time, Fade(WHITE, 0.9f));
        DrawCircle(400, 60, 18, {255, 235, 140, 255});
        DrawEllipse(static_cast<int>(120 - camX * 0.05f), 140, 55, 62, p.farLayer); // morro Dois Irmãos
        DrawEllipse(static_cast<int>(190 - camX * 0.05f), 140, 40, 48, p.farLayer);
        rect(0, 130, W, 38, {30, 135, 200, 255});
        repeat(camX + time * 30, 0.3f, 40, [&](int i, float x) { rect(x, 138.0f + std::abs(hash(i)) % 24, 16, 1, Fade(WHITE, 0.7f)); });
        rect(0, 168, W, 24, {240, 215, 155, 255});
        repeat(camX, 0.7f, 130, [&](int i, float x) { // coqueiros e guarda-sóis
            rect(x, 112, 5, 68, {130, 90, 50, 255});
            for (int k = -2; k <= 2; ++k) DrawEllipse(static_cast<int>(x + k * 13), 112 + std::abs(k) * 5, 12, 4, {40, 140, 60, 255});
            DrawTriangle({x + 62, 162}, {x + 46, 175}, {x + 78, 175}, PARTY[std::abs(i) % 6]);
            rect(x + 61, 175, 2, 12, GRAY);
        });
        rect(0, 190, W, H - 190, p.groundAlt);
        repeat(camX, 1.0f, 8, [&](int i, float x) { // calçadão ondulado
            for (int r = 0; r < 4; ++r) rect(x, 200.0f + r * 20 + std::sin(i * 0.55f) * 6, 9, 8, {40, 40, 45, 255});
        });
        break;
    }
    case Scenery::TUNEL: {
        rect(0, 0, W, 190, {28, 28, 34, 255});
        repeat(camX, 0.8f, 70, [&](int, float x) {
            rect(x, 0, 12, 190, {55, 55, 62, 255});
            rect(x + 28, 40, 24, 6, {255, 240, 180, 255});
            DrawTriangle({x + 40, 46}, {x + 18, 150}, {x + 62, 150}, Fade({255, 240, 180, 255}, 0.07f));
        });
        rect(0, 120, W, 8, p.midLayer);
        pavement(p, camX);
        break;
    }
    case Scenery::METRO: {
        rect(0, 0, W, 190, {205, 205, 190, 255});
        repeat(camX, 0.7f, 16, [&](int, float x) { rect(x, 30, 1, 160, Fade(GRAY, 0.5f)); });
        for (int y = 30; y < 190; y += 12) rect(0, static_cast<float>(y), W, 1, Fade(GRAY, 0.5f));
        rect(0, 76, W, 6, {30, 70, 160, 255});
        repeat(camX + time * 90, 0.5f, 190, [&](int, float x) { // trem passando
            rect(x, 100, 182, 68, {190, 40, 45, 255});
            for (int k = 0; k < 4; ++k) rect(x + 12 + k * 43, 112, 30, 24, {255, 240, 180, 255});
        });
        repeat(camX, 0.9f, 200, [&](int, float x) {
            DrawCircleV({x + 100, 55}, 17, {200, 30, 40, 255});
            DrawCircleV({x + 100, 55}, 10, {205, 205, 190, 255});
            rect(x + 76, 51, 48, 8, {30, 70, 160, 255});
            rect(x, 40, 10, 150, {70, 70, 80, 255});
        });
        pavement(p, camX);
        rect(0, 196, W, 3, YELLOW);
        break;
    }
    case Scenery::PUB: {
        repeat(camX, 0.15f, 60, [&](int i, float x) { rect(x, 60.0f + std::abs(hash(i)) % 40, 52, 130, p.farLayer); });
        DrawCircle(390, 52, 14, {220, 225, 240, 255});
        const Color c[] = {p.midLayer, {60, 80, 75, 255}, {90, 60, 80, 255}};
        houses(camX, 0.6f, 190, 96, false, c, 3);
        repeat(camX, 0.6f, 192, [&](int, float x) {
            rect(x + 14, 148, 66, 14, {20, 60, 40, 255});
            DrawText("THE PUB", static_cast<int>(x) + 22, 150, 10, GOLD);
        });
        repeat(camX, 0.9f, 150, [&](int, float x) { // postes
            rect(x, 110, 3, 80, {20, 20, 25, 255});
            DrawCircleV({x + 1, 108}, 16, Fade({255, 220, 130, 255}, 0.18f));
            DrawCircleV({x + 1, 108}, 4, {255, 225, 140, 255});
        });
        pavement(p, camX);
        break;
    }
    case Scenery::PRACA_NEVADA: {
        repeat(camX, 0.15f, 90, [&](int i, float x) { // cúpulas
            const float y = 100.0f + std::abs(hash(i)) % 30;
            rect(x, y, 34, 90, p.farLayer);
            DrawCircleV({x + 17, y}, 17, p.farLayer);
            DrawTriangle({x + 17, y - 30}, {x + 8, y - 12}, {x + 26, y - 12}, p.farLayer);
        });
        const Color c[] = {p.midLayer, {150, 150, 140, 255}, {95, 120, 140, 255}};
        houses(camX, 0.45f, 188, 84, false, c, 3);
        repeat(camX, 0.8f, 75, [&](int, float x) { // pinheiros
            for (int k = 0; k < 3; ++k) {
                const float y = 140.0f + k * 14;
                DrawTriangle({x, y - 18}, {x - 14 - k * 3.0f, y + 6}, {x + 14 + k * 3.0f, y + 6}, {40, 80, 65, 255});
                DrawTriangle({x, y - 18}, {x - 6, y - 8}, {x + 6, y - 8}, RAYWHITE);
            }
            rect(x - 2, 174, 5, 16, DARKBROWN);
        });
        pavement(p, camX);
        break;
    }
    case Scenery::FERROVIA: {
        repeat(camX, 0.2f, 70, [&](int i, float x) { DrawTriangle({x + 35, 80.0f + std::abs(hash(i)) % 40}, {x - 20, 190}, {x + 90, 190}, p.farLayer); });
        repeat(camX + time * 55, 0.55f, 120, [&](int i, float x) { // vagões de carga
            rect(x, 128, 112, 46, i % 2 ? Color{125, 65, 50, 255} : Color{70, 90, 80, 255});
            rect(x, 124, 112, 5, RAYWHITE);
            DrawCircleV({x + 22, 178}, 8, BLACK);
            DrawCircleV({x + 90, 178}, 8, BLACK);
        });
        pavement(p, camX);
        repeat(camX, 1.0f, 18, [&](int, float x) { rect(x, 240, 8, 24, DARKBROWN); });
        rect(0, 243, W, 3, DARKGRAY);
        rect(0, 258, W, 3, DARKGRAY);
        break;
    }
    case Scenery::CAMINITO: {
        clouds(camX, time, Fade(WHITE, 0.8f));
        const Color c[] = {{230, 70, 55, 255}, {250, 190, 40, 255}, {30, 110, 180, 255}, {40, 150, 100, 255}, {240, 120, 50, 255}};
        houses(camX, 0.25f, 160, 58, true, c, 5);
        houses(camX, 0.6f, 190, 92, false, c, 5);
        repeat(camX, 0.6f, 184, [&](int i, float x) { // varandas
            rect(x + 8, 146, 74, 4, DARKBROWN);
            for (int k = 0; k < 8; ++k) rect(x + 10 + k * 10, 132, 2, 14, DARKBROWN);
            DrawCircleV({x + 40, 128}, 5, PARTY[std::abs(i) % 6]);
        });
        buntings(camX, time);
        pavement(p, camX);
        break;
    }
    case Scenery::ESTADIO_GRANDE:
        clouds(camX, time, Fade(WHITE, 0.6f));
        rect(0, 84, W, 28, p.farLayer);
        repeat(camX, 0.35f, 46, [&](int, float x) { DrawLineEx({x, 84}, {x + 20, 66}, 3, p.farLayer); rect(x, 84, 4, 28, GRAY); });
        rect(0, 62, W, 6, p.farLayer);
        crowd(p, camX, time, hype, false);
        floodlights(camX, 260, 0.10f);
        fenceAndBoards(camX, BR, 3);
        pitch(p, camX);
        break;
    case Scenery::ESTADIO_CLASSICO:
        rect(0, 70, W, 42, p.farLayer);
        repeat(camX, 0.3f, 40, [&](int, float x) { rect(x, 78, 26, 26, {255, 220, 140, 60}); });
        rect(0, 66, W, 6, {90, 95, 115, 255});
        crowd(p, camX, time, hype, false);
        floodlights(camX, 180, 0.22f);
        fenceAndBoards(camX, EU, 3);
        pitch(p, camX);
        break;
    case Scenery::ESTADIO_GELO:
        repeat(camX, 0.2f, 100, [&](int, float x) { rect(x, 64, 60, 50, p.farLayer); rect(x, 60, 60, 5, RAYWHITE); });
        crowd(p, camX, time, hype, false);
        floodlights(camX, 240, 0.12f);
        rect(0, 110, W, 4, RAYWHITE);
        fenceAndBoards(camX, LE, 3);
        pitch(p, camX);
        repeat(camX, 1.0f, 45, [&](int i, float x) { DrawEllipse(static_cast<int>(x), 190, 30, 3 + std::abs(hash(i)) % 3, RAYWHITE); });
        break;
    case Scenery::CALDEIRAO:
        rect(0, 56, W, 58, p.farLayer);
        repeat(camX, 0.3f, 36, [&](int, float x) { rect(x, 56, 18, 58, p.midLayer); }); // faixas verticais
        crowd(p, camX, time, true, true); // a torcida nunca para
        repeat(camX, 0.4f, 90, [&](int i, float x) { // sinalizadores e fumaça
            for (int k = 0; k < 6; ++k) {
                const float t = std::fmod(time * 0.5f + k / 6.0f + i * 0.13f, 1.0f);
                const Color sm = i % 3 == 0 ? Color{120, 195, 240, 255} : i % 3 == 1 ? RAYWHITE : Color{255, 205, 40, 255};
                DrawCircleV({x + std::sin(t * 6 + i) * 8, 150 - t * 95}, 6 + t * 16, Fade(sm, 0.45f * (1 - t)));
            }
        });
        floodlights(camX, 220, 0.14f);
        fenceAndBoards(camX, AR, 3);
        pitch(p, camX);
        break;
    }
}

void zones(const StageConfig& st, float camX) {
    for (const auto& z : st.zones) {
        const float x = z.x - camX;
        if (x > W || x + z.width < 0) continue;
        const int cx = static_cast<int>(x + z.width / 2), gy = static_cast<int>(cfg::GROUND_Y);
        if (z.type == ZoneType::MORRINHO) {
            DrawEllipse(cx, gy + 2, z.width / 2, 6, {150, 100, 55, 255});
            DrawEllipse(cx, gy, z.width / 3, 4, {180, 130, 75, 255});
        } else {
            const bool ice = z.type == ZoneType::GELO;
            DrawEllipse(cx, gy + 3, z.width / 2, 6, ice ? Color{170, 225, 255, 230} : Color{70, 110, 170, 220});
            rect(x + z.width * 0.25f, static_cast<float>(gy), z.width * 0.2f, 1, WHITE);
        }
    }
}

void weather(Weather w, Region r, float camX, float time) {
    if (w == Weather::CHUVA)
        for (int i = 0; i < 130; ++i) {
            const float y = std::fmod(std::abs(hash(i)) % H + time * 420, static_cast<float>(H));
            const float x = std::fmod(std::abs(hash(i + 500)) % 600 - y * 0.35f - camX + 100000.0f, 600.0f) - 60;
            DrawLineV({x, y}, {x - 4, y + 11}, Fade(SKYBLUE, 0.55f));
        }
    if (w == Weather::NEVE)
        for (int i = 0; i < 110; ++i) {
            const float y = std::fmod(std::abs(hash(i)) % H + time * (22 + i % 4 * 9), static_cast<float>(H));
            const float x = std::fmod(std::abs(hash(i + 500)) % W + std::sin(time + i) * 12 - camX * 0.5f + 100000.0f, static_cast<float>(W));
            DrawCircleV({x, y}, 1.0f + i % 3 * 0.6f, Fade(WHITE, 0.9f));
        }
    // Papel picado: Brasil (colorido) e Argentina (branco e azul).
    if (r == Region::BRASIL || r == Region::ARGENTINA) {
        const int n = w == Weather::FUMACA ? 90 : 26;
        for (int i = 0; i < n; ++i) {
            const float y = std::fmod(std::abs(hash(i)) % H + time * (30 + i % 5 * 7), static_cast<float>(H));
            const float x = std::fmod(std::abs(hash(i + 900)) % W + std::sin(time * 2 + i) * 9 - camX + 100000.0f, static_cast<float>(W));
            const Color c = r == Region::ARGENTINA ? (i % 3 ? RAYWHITE : Color{120, 195, 240, 255}) : PARTY[i % 6];
            rect(x, y, 2 + std::fabs(std::sin(time * 6 + i)) * 2, 2, c);
        }
    }
}

void filter(const ScreenFilter& f, float time) {
    if (f.desaturation > 0) DrawRectangle(0, 0, W, H, Fade({128, 132, 140, 255}, f.desaturation * 0.35f));
    DrawRectangle(0, 0, W, H, f.tint);
    if (f.vignette > 0) {
        const Color d = Fade(BLACK, f.vignette), n = Fade(BLACK, 0.0f);
        DrawRectangleGradientH(0, 0, 90, H, d, n);
        DrawRectangleGradientH(W - 90, 0, 90, H, n, d);
        DrawRectangleGradientV(0, H - 50, W, 50, n, d);
    }
    if (f.lensDrops > 0)
        for (int i = 0; i < 14; ++i) {
            const float life = std::fmod(time * 0.35f + i * 0.217f, 1.0f);
            const int cycle = static_cast<int>(time * 0.35f + i * 0.217f);
            const Vector2 p{static_cast<float>(std::abs(hash(i * 37 + cycle)) % W), 34 + std::abs(hash(i + cycle * 91)) % 200 + life * 12};
            DrawCircleV(p, 3.0f + i % 3, Fade(SKYBLUE, 0.22f * f.lensDrops * (1 - life)));
            DrawCircleV({p.x - 1, p.y - 1}, 1, Fade(WHITE, f.lensDrops * (1 - life)));
        }
    if (f.scanlines > 0)
        for (int y = 0; y < H; y += 3) DrawRectangle(0, y, W, 1, Fade(BLACK, 0.3f * f.scanlines));
    if (f.noise > 0)
        for (int i = 0; i < static_cast<int>(220 * f.noise); ++i)
            DrawRectangle(GetRandomValue(0, W - 1), GetRandomValue(0, H - 1), 1, 1, Fade(WHITE, 0.35f));
}
} // namespace scenery
