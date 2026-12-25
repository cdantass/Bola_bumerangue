#pragma once
#include <string>
#include <vector>
#include "raylib.h"

// Elenco: nomes, números e aparência ficam só aqui (fácil de trocar depois).
// As peças são as camadas de assets/personagens/craque (tools/exportar_craque.py).
enum class Cabelo { Careca, Moicano, Topete, BlackPower, Coque, Comprido, MeiaLua, Trancas, Curto };
enum class Olhos { Tranquilo, Arregalado, Bravo, Sonolento, Oculos };
enum class Boca { MeioSorriso, Sorrisao, Serio, Lingua, Janelinha };
enum class Barba { Nenhuma, Cavanhaque, Cheia, Bigode };
enum class Acessorio { Nenhum, Faixa, Brinco, Bone };
enum class Festa { Careta, Siu, Sambinha, Zen, Aviaozinho, Nenem };

struct Look {
    std::string name, number;
    Color skin, hair, shirt, stripe, shorts, boots; // stripe.a == 0: camisa lisa
    int rosto = 0;                                  // 0 fino, 1 quadrado, 2 redondo
    Cabelo cabelo = Cabelo::Curto;
    Olhos olhos = Olhos::Tranquilo;
    Boca boca = Boca::MeioSorriso;
    Barba barba = Barba::Nenhuma;
    Acessorio acessorio = Acessorio::Nenhum;
    Festa festa = Festa::Careta;
    std::string cabeca;                             // cabeça pronta (craques); vazio = montada por peças
};

namespace roster {
constexpr Color NONE{0, 0, 0, 0}, GOLDEN{240, 190, 40, 255}, DARK{36, 26, 24, 255}, WHITEISH{240, 240, 245, 255};

inline const std::vector<Look>& stars() {
    static const std::vector<Look> v{
        {"NEYMARRA JR", "10", {204, 142, 100, 255}, DARK, {250, 208, 40, 255}, NONE, {34, 82, 190, 255}, {30, 200, 170, 255},
         0, Cabelo::Moicano, Olhos::Tranquilo, Boca::MeioSorriso, Barba::Nenhuma, Acessorio::Brinco, Festa::Careta, "neymarra"},
        {"CRISTIANO PENALDO", "7", {212, 146, 98, 255}, DARK, {196, 32, 48, 255}, NONE, {20, 110, 70, 255}, WHITEISH,
         1, Cabelo::Topete, Olhos::Tranquilo, Boca::Sorrisao, Barba::Nenhuma, Acessorio::Nenhum, Festa::Siu, "penaldo"},
        {"VINICIUS VÉIO", "7", {122, 76, 54, 255}, DARK, {238, 238, 244, 255}, NONE, {238, 238, 244, 255}, {230, 60, 150, 255},
         0, Cabelo::Curto, Olhos::Arregalado, Boca::Sorrisao, Barba::Nenhuma, Acessorio::Nenhum, Festa::Sambinha, "vini"},
        {"ROLANDI", "9", {246, 200, 170, 255}, {250, 216, 110, 255}, {110, 190, 236, 255}, NONE, WHITEISH, {60, 60, 84, 255},
         1, Cabelo::Coque, Olhos::Tranquilo, Boca::Serio, Barba::Nenhuma, Acessorio::Nenhum, Festa::Zen, "rolandi"},
    };
    return v;
}

inline const std::vector<Look>& defenders() {
    static const std::vector<Look> v{
        {"PEPINO", "3", {190, 135, 100, 255}, {90, 70, 60, 255}, {190, 20, 45, 255}, NONE, {20, 110, 60, 255}, WHITEISH,
         1, Cabelo::Careca, Olhos::Bravo, Boca::Serio, Barba::Cavanhaque, Acessorio::Nenhum, Festa::Careta, ""},
        {"VAN DIQUE", "4", {140, 95, 65, 255}, {30, 20, 16, 255}, {245, 120, 25, 255}, NONE, {45, 45, 60, 255}, WHITEISH,
         1, Cabelo::Coque, Olhos::Bravo, Boca::Serio, Barba::Cheia, Acessorio::Nenhum, Festa::Careta, ""},
        {"MARQUITOS", "5", {190, 135, 95, 255}, {45, 30, 22, 255}, {40, 60, 130, 255}, NONE, {240, 240, 240, 255}, {230, 60, 60, 255},
         0, Cabelo::Curto, Olhos::Bravo, Boca::MeioSorriso, Barba::Bigode, Acessorio::Nenhum, Festa::Careta, ""},
    };
    return v;
}

inline const Look& ballBoy() {
    static const Look l{"", "", {220, 165, 125, 255}, {70, 45, 30, 255}, {60, 120, 230, 255}, {150, 230, 40, 255}, {70, 70, 80, 255},
                        {70, 70, 80, 255}, 2, Cabelo::Curto, Olhos::Arregalado, Boca::Janelinha, Barba::Nenhuma,
                        Acessorio::Bone, Festa::Careta, ""};
    return l;
}

inline const Look& ramos() {
    static const Look l{"SERJÃO RAMPAS", "4", {205, 150, 110, 255}, {85, 55, 35, 255}, WHITEISH, NONE, {230, 230, 235, 255}, GOLDEN,
                        1, Cabelo::Comprido, Olhos::Bravo, Boca::Serio, Barba::Cheia, Acessorio::Faixa, Festa::Careta, ""};
    return l;
}
inline const Look& fenomeno() {
    static const Look l{"RONALDÃO", "9", {165, 115, 80, 255}, {40, 28, 24, 255}, {250, 215, 40, 255}, NONE, {30, 80, 190, 255}, GOLDEN,
                        2, Cabelo::MeiaLua, Olhos::Tranquilo, Boca::Janelinha, Barba::Nenhuma, Acessorio::Nenhum, Festa::Careta, ""};
    return l;
}
inline const Look& viking() {
    static const Look l{"HAALÃO", "9", {235, 190, 160, 255}, {245, 210, 110, 255}, {120, 190, 235, 255}, NONE, WHITEISH, GOLDEN,
                        1, Cabelo::Comprido, Olhos::Bravo, Boca::Sorrisao, Barba::Cavanhaque, Acessorio::Faixa, Festa::Zen, ""};
    return l;
}
inline const Look& levandogol() {
    static const Look l{"LEVANDOGOL", "9", {225, 175, 140, 255}, {95, 70, 45, 255}, {245, 245, 245, 255}, {200, 35, 45, 255},
                        {190, 30, 40, 255}, GOLDEN, 1, Cabelo::Topete, Olhos::Bravo, Boca::MeioSorriso, Barba::Nenhuma,
                        Acessorio::Nenhum, Festa::Careta, ""};
    return l;
}
inline const Look& zagueirao() {
    static const Look l{"DAVI LUIZÃO", "4", {226, 176, 138, 255}, {150, 96, 44, 255}, {196, 32, 48, 255}, {40, 34, 44, 255},
                        {40, 34, 44, 255}, GOLDEN, 1, Cabelo::BlackPower, Olhos::Bravo, Boca::Sorrisao, Barba::Cavanhaque,
                        Acessorio::Nenhum, Festa::Careta, ""};
    return l;
}
inline const Look& goleiro() {
    static const Look l{"TAFARÉU", "1", {238, 190, 156, 255}, {236, 200, 110, 255}, {40, 190, 110, 255}, NONE, {24, 90, 60, 255},
                        WHITEISH, 0, Cabelo::Curto, Olhos::Arregalado, Boca::Serio, Barba::Nenhuma, Acessorio::Nenhum,
                        Festa::Careta, ""};
    return l;
}
inline const Look& dantao() {
    static const Look l{"DANTÃO", "3", {126, 82, 58, 255}, {34, 24, 22, 255}, {245, 120, 25, 255}, NONE, {34, 30, 40, 255}, WHITEISH,
                        1, Cabelo::BlackPower, Olhos::Bravo, Boca::Sorrisao, Barba::Nenhuma, Acessorio::Faixa, Festa::Careta, ""};
    return l;
}
inline const Look& dida() {
    static const Look l{"DIDÁ", "1", {96, 62, 46, 255}, {28, 20, 20, 255}, {150, 160, 178, 255}, {36, 40, 60, 255}, {36, 40, 60, 255},
                        GOLDEN, 0, Cabelo::Careca, Olhos::Tranquilo, Boca::Serio, Barba::Nenhuma, Acessorio::Nenhum,
                        Festa::Careta, ""};
    return l;
}
inline const Look& messi() {
    static const Look l{"LIONEL MÉCI", "10", {220, 165, 130, 255}, {110, 70, 40, 255}, {240, 245, 250, 255}, {110, 190, 235, 255},
                        {50, 50, 66, 255}, GOLDEN, 0, Cabelo::Curto, Olhos::Sonolento, Boca::MeioSorriso, Barba::Cheia,
                        Acessorio::Nenhum, Festa::Careta, ""};
    return l;
}
} // namespace roster
