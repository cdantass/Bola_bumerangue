#include "Creator.h"
#include <cmath>
#include <cstdio>
#include <vector>
#include "raylib.h"
#include "Constants.h"
#include "Sprites.h"

namespace {
constexpr std::size_t NOME_MAX = 14;
const std::vector<Color> PELES{{250, 214, 186, 255}, {232, 176, 134, 255}, {204, 142, 100, 255}, {168, 112, 76, 255},
                               {122, 76, 54, 255}, {86, 54, 40, 255}};
const std::vector<Color> CABELOS{{40, 28, 24, 255}, {96, 60, 38, 255}, {168, 84, 40, 255}, {236, 196, 96, 255},
                                 {214, 214, 222, 255}, {214, 50, 60, 255}, {60, 130, 230, 255}, {240, 110, 180, 255}, {70, 180, 90, 255}};
const std::vector<Color> ROUPAS{{250, 208, 40, 255}, {34, 82, 190, 255}, {196, 32, 48, 255}, {238, 238, 244, 255},
                                {30, 200, 170, 255}, {30, 130, 70, 255}, {110, 190, 236, 255}, {48, 46, 60, 255},
                                {245, 120, 25, 255}, {130, 70, 190, 255}, {230, 60, 150, 255}};

struct Option { const char* label; std::vector<const char*> names; const std::vector<Color>* colors; };
const std::array<Option, Creator::ROWS>& options() {
    static const std::array<Option, Creator::ROWS> o{{
        {"NOME", {}, nullptr},
        {"NÚMERO", {}, nullptr},
        {"PELE", {}, &PELES},
        {"ROSTO", {"FINO", "QUADRADO", "REDONDO"}, nullptr},
        {"CABELO", {"CARECA", "MOICANO", "TOPETE", "BLACK POWER", "COQUE", "COMPRIDO", "MEIA-LUA 2002", "TRANÇAS", "CURTO"}, nullptr},
        {"COR DO CABELO", {}, &CABELOS},
        {"OLHOS", {"TRANQUILO", "ARREGALADO", "BRAVO", "SONOLENTO", "ÓCULOS ESCUROS"}, nullptr},
        {"BOCA", {"MEIO SORRISO", "SORRISÃO", "SÉRIO", "LÍNGUA DE FORA", "JANELINHA"}, nullptr},
        {"BARBA", {"SEM BARBA", "CAVANHAQUE", "BARBA CHEIA", "BIGODE"}, nullptr},
        {"ACESSÓRIO", {"NENHUM", "FAIXA", "BRINCO", "BONÉ"}, nullptr},
        {"CAMISA", {}, &ROUPAS},
        {"LISTRAS", {"SEM LISTRAS"}, &ROUPAS},
        {"CALÇÃO", {}, &ROUPAS},
        {"CHUTEIRA", {}, &ROUPAS},
        {"COMEMORAÇÃO", {"CARETA", "SIIIU!", "SAMBINHA", "ZEN", "AVIÃOZINHO", "EMBALA NENÉM"}, nullptr},
    }};
    return o;
}
int count(int row) { // quantas opções a linha tem (as listras têm "sem listras" + cores)
    if (row == Creator::NOME) return 1;
    if (row == Creator::NUMERO) return 100;
    const Option& o = options()[row];
    return static_cast<int>(o.names.size() + (o.colors ? o.colors->size() : 0));
}
std::string savePath() { return std::string(GetApplicationDirectory()) + "craque.txt"; }
bool allowed(int c) { return c == ' ' || c == '-' || (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 0xC0 && c <= 0xDC && c != 0xD7); }
} // namespace

void Creator::load() {
    char* txt = FileExists(savePath().c_str()) ? LoadFileText(savePath().c_str()) : nullptr;
    if (!txt) return;
    Data d;
    const std::string s = txt;
    UnloadFileText(txt);
    const std::size_t nl = s.find_first_of("\r\n");
    d.name.clear();
    int n = 0;
    for (std::size_t i = 0; i < nl && i < s.size() && d.name.size() < NOME_MAX * 2; ) { // arquivo editado à mão não quebra nada
        int bytes = 0;
        const int c = GetCodepointNext(s.c_str() + i, &bytes);
        if (allowed(c) && n < static_cast<int>(NOME_MAX)) { d.name.append(s, i, bytes); ++n; }
        i += bytes > 0 ? bytes : 1;
    }
    const char* p = nl == std::string::npos ? "" : s.c_str() + nl;
    for (int r = NUMERO; r < ROWS; ++r) {
        int v = 0, used = 0;
        if (std::sscanf(p, "%d%n", &v, &used) != 1) return; // incompleto: ignora
        d.v[r] = v >= 0 && v < count(r) ? v : 0;
        p += used;
    }
    if (d.name.empty()) d.name = "CRAQUE";
    data_ = d;
    saved_ = true;
}

void Creator::save() {
    while (!data_.name.empty() && data_.name.back() == ' ') data_.name.pop_back();
    if (data_.name.empty()) data_.name = "CRAQUE";
    std::string s = data_.name + "\n";
    for (int r = NUMERO; r < ROWS; ++r) s += std::to_string(data_.v[r]) + (r + 1 < ROWS ? " " : "\n");
    SaveFileText(savePath().c_str(), s.data());
    saved_ = true;
}

void Creator::open() {
    backup_ = data_;
    row_ = NOME;
}

void Creator::change(int dx) {
    if (row_ == NOME) return;
    data_.v[row_] = (data_.v[row_] + dx + count(row_)) % count(row_);
}

void Creator::type(int c) {
    if (row_ != NOME) return;
    if ((c >= 'a' && c <= 'z') || (c >= 0xE0 && c <= 0xFC && c != 0xF7)) c -= 32;
    if (!allowed(c) || GetCodepointCount(data_.name.c_str()) >= static_cast<int>(NOME_MAX)) return;
    int bytes = 0;
    const char* u = CodepointToUTF8(c, &bytes);
    data_.name.append(u, bytes);
}

void Creator::erase() {
    if (row_ != NOME || data_.name.empty()) return;
    while (data_.name.size() > 1 && (data_.name.back() & 0xC0) == 0x80) data_.name.pop_back();
    data_.name.pop_back();
}

void Creator::randomize() {
    for (int r = NUMERO; r < ROWS; ++r) data_.v[r] = GetRandomValue(0, count(r) - 1);
    if (GetRandomValue(0, 2)) data_.v[LISTRAS] = 0; // camisa lisa é mais comum
    if (data_.v[LISTRAS] == data_.v[CAMISA] + 1) data_.v[LISTRAS] = 0;
}

Look Creator::look() const {
    const auto& v = data_.v;
    Look l;
    l.name = data_.name;
    l.number = std::to_string(v[NUMERO]);
    l.skin = PELES[v[PELE]];
    l.hair = CABELOS[v[COR_CABELO]];
    l.shirt = ROUPAS[v[CAMISA]];
    l.stripe = v[LISTRAS] ? ROUPAS[v[LISTRAS] - 1] : roster::NONE;
    l.shorts = ROUPAS[v[CALCAO]];
    l.boots = ROUPAS[v[CHUTEIRA]];
    l.rosto = v[ROSTO];
    l.cabelo = static_cast<Cabelo>(v[CABELO]);
    l.olhos = static_cast<Olhos>(v[OLHOS]);
    l.boca = static_cast<Boca>(v[BOCA]);
    l.barba = static_cast<Barba>(v[BARBA]);
    l.acessorio = static_cast<Acessorio>(v[ACESSORIO]);
    l.festa = static_cast<Festa>(v[FESTA]);
    return l;
}

void Creator::draw(float time) const {
    DrawRectangle(0, 0, cfg::SCREEN_W, cfg::SCREEN_H, {8, 60, 48, 255});
    for (int i = 0; i < 8; ++i) DrawRectangle(i * 80, 0, 40, cfg::SCREEN_H, {10, 70, 55, 255});
    DrawText("CRIAR CRAQUE", 25, 17, 20, BLACK);
    DrawText("CRIAR CRAQUE", 24, 16, 20, YELLOW);

    // Prévia grande em 2x: comemora na linha da comemoração, corre nas de roupa, parado no resto.
    const Look l = look();
    const Texture2D t = sprites::craque(l, false, true);
    DrawEllipse(140, 300, 74, 13, {5, 36, 30, 255});
    const int festa = sprites::FESTAS + static_cast<int>(l.festa);
    if (row_ == FESTA) sprites::drawUi(t, festa, sprites::quadroFesta(l.festa, std::fmod(time, 3.0f)), 140, 298, 2);
    else if (row_ >= CAMISA) sprites::drawUi(t, sprites::CORRIDA, static_cast<int>(time * 14) % 10, 140, 298, 2);
    else sprites::drawUi(t, sprites::PARADO, static_cast<int>(time * 7) % 6, 140, 298, 2);
    DrawText(l.name.c_str(), 140 - MeasureText(l.name.c_str(), 20) / 2, 318, 20, RAYWHITE);

    const int x = 290, w = 330;
    for (int r = 0; r < ROWS; ++r) {
        const int y = 18 + r * 19;
        const bool on = r == row_;
        const Option& o = options()[r];
        DrawRectangle(x, y, w, 17, on ? Color{250, 208, 40, 255} : Color{6, 44, 36, 255});
        const Color ink = on ? Color{30, 20, 34, 255} : RAYWHITE;
        DrawText(o.label, x + 8, y + 4, 10, ink);
        const int vx = x + 140, v = data_.v[r], names = static_cast<int>(o.names.size());
        if (on && r != NOME) { DrawText("<", vx - 12, y + 4, 10, ink); DrawText(">", x + w - 14, y + 4, 10, ink); }
        if (r == NOME) DrawText(TextFormat("%s%s", data_.name.c_str(), on && static_cast<int>(time * 2) % 2 == 0 ? "_" : ""), vx, y + 4, 10, ink);
        else if (r == NUMERO) DrawText(TextFormat("%d", v), vx, y + 4, 10, ink);
        else if (v < names) DrawText(o.names[v], vx, y + 4, 10, ink);
        else for (int k = 0; k < static_cast<int>(o.colors->size()); ++k) { // amostras de cor
            const bool sel = k == v - names;
            if (sel) DrawRectangle(vx + k * 15 - 2, y + 1, 15, 15, on ? Color{30, 20, 34, 255} : RAYWHITE);
            DrawRectangle(vx + k * 15, y + 3, 11, 11, (*o.colors)[k]);
        }
    }
    const char* help = typing() ? "Digite o nome    Setas: escolher    ENTER salvar    ESC voltar"
                      : "Setas: escolher e mudar    R: sortear    ENTER salvar    ESC voltar";
    DrawText(help, cfg::SCREEN_W - 20 - MeasureText(help, 10), 322, 10, {190, 230, 210, 255});
}
