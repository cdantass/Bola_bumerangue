#include "Sprites.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <map>
#include <vector>
#include "Constants.h"

namespace {
constexpr int CW = 128, CH = 120, PE_X = 64, PE_Y = 112, COLS = 10;
constexpr int SHEET_W = CW * COLS;
constexpr int LINHAS_BASE = sprites::FESTAS, LINHAS_TODAS = sprites::GARUPA + 1;
constexpr std::size_t MAX_CRAQUES = 24;

struct Pix { int i; Color c; };
using Layer = std::vector<Pix>;                  // só os pixels pintados: ocupa pouco e monta rápido
struct Cached { Texture2D tex; unsigned long used; };
struct NumberAt { int row, col, x, y; };

std::map<std::string, Layer> layers;
std::map<std::string, Cached> craques;
std::map<std::string, Texture2D> streets;
std::vector<NumberAt> numbers;
std::array<Layer, 10> digits;
Texture2D ballTex{};
unsigned long tick = 0;
bool numbersLoaded = false;

const std::string& root() {
    static const std::string dir = [] {
        const std::string app = GetApplicationDirectory();
        for (const std::string& d : {app + "assets", app + "../assets", app + "../../assets", std::string("assets")})
            if (DirectoryExists((d + "/personagens/craque").c_str())) return d;
        TraceLog(LOG_WARNING, "Pasta assets nao encontrada: personagens nao serao desenhados");
        return std::string();
    }();
    return dir;
}

Layer readLayer(const std::string& file) {
    Layer out;
    if (root().empty()) return out;
    Image im = LoadImage((root() + "/" + file).c_str());
    if (!im.data) return out;
    ImageFormat(&im, PIXELFORMAT_UNCOMPRESSED_R8G8B8A8);
    const Color* p = static_cast<const Color*>(im.data);
    for (int i = 0; i < im.width * im.height; ++i)
        if (p[i].a > 127) out.push_back({i, p[i]});
    UnloadImage(im);
    return out;
}

const Layer& layer(const std::string& name) {
    const auto it = layers.find(name);
    return it != layers.end() ? it->second : layers.emplace(name, readLayer("personagens/craque/" + name + ".png")).first->second;
}

void loadNumbers() {
    if (numbersLoaded || root().empty()) return;
    numbersLoaded = true;
    if (char* txt = LoadFileText((root() + "/personagens/craque/numeros.txt").c_str())) {
        NumberAt n{};
        int used = 0;
        for (const char* p = txt; std::sscanf(p, "%d %d %d %d%n", &n.row, &n.col, &n.x, &n.y, &used) == 4; p += used)
            numbers.push_back(n);
        UnloadFileText(txt);
    }
    for (const Pix& p : readLayer("personagens/craque/digitos.png")) { // tira de 80x10, 8 px por dígito
        const int x = p.i % 80;
        digits[x / 8].push_back({(p.i / 80) * 8 + x % 8, p.c});
    }
}

// Cores-chave do exportador: 100 = cor cheia. Os canais ligados dizem qual peça é.
Color recolor(Color c, const Look& l, int x) {
    const int v = std::max({c.r, c.g, c.b});
    const bool r = c.r > 0, g = c.g > 0, b = c.b > 0;
    if ((r && c.r != v) || (g && c.g != v) || (b && c.b != v) || (r && g && b) || !(r || g || b)) return c;
    Color base = l.skin;
    if (r && g) base = l.shorts;
    else if (g && b) base = l.boots;
    else if (g) base = l.hair;
    else if (b) base = l.stripe.a > 0 && ((x % CW) / 4) % 2 == 0 ? l.stripe : l.shirt;
    auto mul = [v](unsigned char k) { return static_cast<unsigned char>(std::min(255, k * v / 100)); };
    return {mul(base.r), mul(base.g), mul(base.b), 255};
}

Texture2D compose(const Look& l, bool descalco, int rows) {
    Image im = GenImageColor(SHEET_W, rows * CH, BLANK);
    Color* px = static_cast<Color*>(im.data);
    const int limit = SHEET_W * rows * CH;
    auto put = [&](const std::string& name) {
        for (const Pix& p : layer(name))
            if (p.i < limit) px[p.i] = recolor(p.c, l, p.i % SHEET_W);
    };
    auto piece = [&](const char* kind, int k) { put(kind + std::to_string(k)); };

    put(descalco ? "descalco" : "corpo");
    loadNumbers();
    const bool light = l.shirt.r * 3 + l.shirt.g * 6 + l.shirt.b > 1500;
    const Color ink = light ? Color{20, 90, 60, 255} : RAYWHITE;
    for (const NumberAt& n : numbers) {
        if (n.row >= rows) continue;
        int x = n.x - static_cast<int>(l.number.size()) * 3 - 1;
        for (char ch : l.number) {
            if (ch < '0' || ch > '9') continue;
            for (const Pix& d : digits[ch - '0']) {
                const int i = (n.row * CH + n.y - 5 + d.i / 8) * SHEET_W + n.col * CW + x + d.i % 8;
                if (i >= 0 && i < limit && px[i].a > 0) px[i] = ink;
            }
            x += 6;
        }
    }
    if (!l.cabeca.empty()) put(l.cabeca);
    else {
        piece("rosto", l.rosto);
        if (l.barba != Barba::Nenhuma) piece("barba", static_cast<int>(l.barba));
        piece("boca", static_cast<int>(l.boca));
        piece("olhos", static_cast<int>(l.olhos));
        piece("cabelo", static_cast<int>(l.cabelo));
        if (l.acessorio != Acessorio::Nenhum) piece("acessorio", static_cast<int>(l.acessorio));
    }
    put("frente");
    const Texture2D t = LoadTextureFromImage(im);
    UnloadImage(im);
    return t;
}

std::string keyFor(const Look& l, bool descalco, bool festas) {
    std::string k = l.cabeca + "|" + l.number + (descalco ? "|d" : "|c") + (festas ? "f" : "");
    for (Color c : {l.skin, l.hair, l.shirt, l.stripe, l.shorts, l.boots}) k += TextFormat("|%08x", ColorToInt(c));
    for (int n : {l.rosto, static_cast<int>(l.cabelo), static_cast<int>(l.olhos), static_cast<int>(l.boca),
                  static_cast<int>(l.barba), static_cast<int>(l.acessorio)}) k += "," + std::to_string(n);
    return k;
}
} // namespace

namespace sprites {
bool ready() { return !root().empty(); }
std::string assetPath(const std::string& file) { return root() + "/" + file; }

Texture2D craque(const Look& look, bool descalco, bool festas) {
    ++tick;
    const std::string key = keyFor(look, descalco, festas);
    const auto it = craques.find(key);
    if (it != craques.end()) { it->second.used = tick; return it->second.tex; }
    if (craques.size() >= MAX_CRAQUES) { // solta o que está há mais tempo sem uso
        const auto old = std::min_element(craques.begin(), craques.end(),
                                          [](const auto& a, const auto& b) { return a.second.used < b.second.used; });
        UnloadTexture(old->second.tex);
        craques.erase(old);
    }
    const Texture2D t = compose(look, descalco, festas ? LINHAS_TODAS : LINHAS_BASE);
    craques[key] = {t, tick};
    return t;
}

Texture2D rua(const std::string& nome) {
    const auto it = streets.find(nome);
    if (it != streets.end()) return it->second;
    const Texture2D t = ready() ? LoadTexture((root() + "/personagens/" + nome + ".png").c_str()) : Texture2D{};
    streets[nome] = t;
    return t;
}

int quadroPasso(float unidades, float passo, int quadros) {
    const float u = unidades * cfg::VIEW / passo;
    return static_cast<int>((u - std::floor(u)) * quadros) % quadros;
}

int quadroFesta(Festa f, float t) {
    if (f == Festa::Siu) return t < 0.35f ? 0 : t < 0.52f ? 1 : t < 0.70f ? 2 : t < 0.86f ? 3 : 4 + static_cast<int>(t * 8) % 4;
    const float fps = f == Festa::Zen || f == Festa::Nenem ? 6.0f : f == Festa::Careta ? 8.0f : 11.0f;
    return static_cast<int>(t * fps) % 8;
}

void draw(Texture2D t, int linha, int col, Vector2 pe, int facing, bool flash, Color tint) {
    if (t.id == 0) return;
    const Rectangle src{static_cast<float>(col * CW), static_cast<float>(linha * CH),
                        static_cast<float>(facing < 0 ? -CW : CW), static_cast<float>(CH)};
    const Rectangle dst{(std::round(pe.x * cfg::VIEW) - PE_X) / cfg::VIEW, (std::round(pe.y * cfg::VIEW) - PE_Y) / cfg::VIEW,
                        CW / cfg::VIEW, CH / cfg::VIEW};
    DrawTexturePro(t, src, dst, {0, 0}, 0, tint);
    if (!flash) return;
    BeginBlendMode(BLEND_ADDITIVE); // dano: clareia o sprite inteiro
    for (int i = 0; i < 3; ++i) DrawTexturePro(t, src, dst, {0, 0}, 0, WHITE);
    EndBlendMode();
}

void drawUi(Texture2D t, int linha, int col, int x, int y, int escala) {
    if (t.id == 0) return;
    const float e = static_cast<float>(escala);
    DrawTexturePro(t, {static_cast<float>(col * CW), static_cast<float>(linha * CH), CW, CH},
                   {x - PE_X * e, y - PE_Y * e, CW * e, CH * e}, {0, 0}, 0, WHITE);
}

void ball(Vector2 c, float giro) {
    if (ballTex.id == 0 && ready()) ballTex = LoadTexture((root() + "/bola.png").c_str());
    const int k = (static_cast<int>(std::floor(giro)) % 4 + 4) % 4;
    const float n = static_cast<float>(ballTex.height);
    DrawTexturePro(ballTex, {k * n, 0, n, n},
                   {(std::round(c.x * cfg::VIEW) - n / 2) / cfg::VIEW, (std::round(c.y * cfg::VIEW) - n / 2) / cfg::VIEW,
                    n / cfg::VIEW, n / cfg::VIEW}, {0, 0}, 0, WHITE);
}

void shadow(float x, float largura) {
    DrawEllipse(static_cast<int>(x), static_cast<int>(cfg::GROUND_Y), largura, 3, {12, 12, 40, 95});
}

void text(const char* s, float x, float y, int px, Color c) {
    const Font f = GetFontDefault();
    const float size = px / cfg::VIEW, gap = px / 10.0f / cfg::VIEW, one = 1.0f / cfg::VIEW;
    const float w = MeasureTextEx(f, s, size, gap).x;
    const Vector2 at{std::round((x - w / 2) * cfg::VIEW) / cfg::VIEW, std::round(y * cfg::VIEW) / cfg::VIEW};
    DrawTextEx(f, s, {at.x + one, at.y + one}, size, gap, BLACK);
    DrawTextEx(f, s, at, size, gap, c);
}

void unload() {
    for (auto& c : craques) UnloadTexture(c.second.tex);
    for (auto& s : streets) if (s.second.id) UnloadTexture(s.second);
    if (ballTex.id) UnloadTexture(ballTex);
    craques.clear();
    streets.clear();
    layers.clear();
    ballTex = {};
}
} // namespace sprites
