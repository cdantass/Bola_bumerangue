#include "StageData.h"

namespace {
using E = EnemyType;
using P = PowerType;
using S = Scenery;
using B = BossKind;
using W = Weather;
using R = Region;
constexpr StageType STADIUM = StageType::STADIUM;
constexpr StageType CITY = StageType::CITY_TRANSITION;

// ------------------------------------------------------------ Transmissões
const BroadcastTheme BRASIL_TV{
    "TV PELADA", "AO VIVO", "GOOOL!",
    {0, 140, 70, 255}, {250, 210, 30, 255}, {255, 255, 255, 255}, {30, 80, 200, 255},
    {{255, 150, 30, 24}, 0.10f, 0.0f, 0.0f, 0.0f, 0.0f}, 1.0f, false, 1.2f};
const BroadcastTheme OCIDENTE_TV{
    "NIGHT SPORTS", "LIVE", "GOAL!",
    {14, 22, 46, 235}, {170, 178, 190, 255}, {235, 238, 245, 255}, {120, 190, 255, 255},
    {{30, 60, 130, 45}, 0.55f, 0.10f, 0.8f, 0.0f, 0.0f}, 0.8f, false, 0.8f};
const BroadcastTheme ORIENTE_TV{
    "CANAL ARENA 1", "DIRETO", "GOL!",
    {95, 98, 105, 245}, {185, 35, 35, 255}, {240, 240, 235, 255}, {255, 190, 60, 255},
    {{80, 110, 165, 26}, 0.30f, 0.40f, 0.0f, 0.6f, 0.5f}, 1.0f, false, 1.0f};
const BroadcastTheme ARGENTINA_TV{
    "PASIÓN TV", "EN VIVO", "¡GOLAZO!",
    {20, 70, 160, 255}, {120, 195, 240, 255}, {255, 255, 255, 255}, {255, 205, 30, 255},
    {{120, 190, 255, 18}, 0.25f, 0.0f, 0.0f, 0.0f, 0.15f}, 1.6f, true, 1.5f};

StagePalette pal(Color a, Color b, Color c, Color d, Color g, Color h) { return {a, b, c, d, g, h}; }
ArenaDef boss(float x, S s, B who, P crate = P::Triplo) { return {x, s, {}, {{120, crate}}, -1, B::NENHUM, who}; }

// ---------------------------------------------------------------- Brasil
StageConfig varzea() {
    return {"Campinho de Várzea", STADIUM, R::BRASIL, W::SOL,
        pal({90, 165, 240, 255}, {255, 205, 135, 255}, {90, 140, 90, 255}, {200, 110, 70, 255},
            {105, 150, 55, 255}, {170, 120, 70, 255}),
        {1.0f, 1.1f, 1.0f},
        {{ZoneType::MORRINHO, 620, 50}, {ZoneType::MORRINHO, 1100, 50}, {ZoneType::MORRINHO, 1600, 50}},
        {{0, S::VARZEA, {{E::Zagueiro, 330}, {E::Zagueiro, 520}}, {}},
         {440, S::VARZEA, {{E::Zagueiro, 360}, {E::Gandula, 430}, {E::Zagueiro, 600}}, {{210, P::Fogo}}},
         {920, S::VARZEA, {{E::Zagueiro, 410}, {E::Mascote, 540}}, {}, 250},
         {1400, S::VARZEA, {{E::Zagueiro, 350}, {E::Mascote, 480}, {E::Gandula, 440}}, {{200, P::Energetico}}},
         boss(1880, S::VARZEA, B::RAMOS)}};
}
// Rio de Janeiro: quadra na favela, ladeira, praia comprida e a estação do bondinho.
StageConfig rio() {
    return {"Rio de Janeiro", CITY, R::BRASIL, W::SOL,
        pal({70, 175, 250, 255}, {255, 220, 160, 255}, {50, 125, 85, 255}, {230, 120, 80, 255},
            {175, 160, 145, 255}, {235, 232, 220, 255}),
        {}, {},
        // Quadra: duelo de chutes. Ladeira: desviar do embalo. Praia: furar as pranchas longe da areia.
        {{0, S::FAVELA, {{E::Zagueiro, 330}, {E::Embaixador, 500}}, {}},
         {420, S::FAVELA, {{E::Embaixador, 380}, {E::Mascote, 540}, {E::Embaixador, 760}}, {{210, P::Fogo}}},
         {860, S::FAVELA, {{E::Skatista, 400}, {E::Skatista, 560, 1.1f}, {E::Skatista, 820, 1.2f}}, {{150, P::Energetico}}},
         {1340, S::ORLA, {{E::Zagueiro, 340}, {E::Surfista, 480}}, {}},
         {1800, S::ORLA, {{E::Surfista, 350}, {E::Gandula, 460}, {E::Surfista, 760}}, {{230, P::Triplo}}},
         {2280, S::ORLA, {{E::Zagueiro, 340, 1.2f}, {E::Surfista, 480}, {E::Gandula, 780}}, {}, 200},
         {2760, S::ORLA, {{E::Skatista, 420}, {E::Surfista, 480}, {E::Skatista, 800, 1.1f}}, {{170, P::Energetico}}},
         {3250, S::ORLA, {{E::Embaixador, 420}, {E::Surfista, 500, 1.2f}, {E::Embaixador, 800}}, {{220, P::Fogo}}},
         {3740, S::ORLA, {{E::Surfista, 360, 1.2f}, {E::Zagueiro, 500, 1.3f}, {E::Surfista, 780, 1.3f}}, {{170, P::Energetico}}},
         {3940, S::ORLA, {}, {}}},
        Backdrop::RIO,
        {{0, "QUADRA DA FAVELA"}, {750, "LADEIRA"}, {1345, "PRAIA DE COPACABANA", "copacabana.ogg", "mar.ogg"},
         {4100, "ESTAÇÃO DO BONDINHO", "copacabana.ogg", "mar.ogg"}},
        {}, 60, 4220,
        {{1725, 15, 2}, {2105, 16, 3}, {2610, 17, 4}, {3140, 14, 1}, {3630, 18, 5}}};
}
StageConfig maracana() {
    return {"Maracanã", STADIUM, R::BRASIL, W::SOL,
        pal({35, 95, 190, 255}, {255, 160, 100, 255}, {205, 205, 212, 255}, {40, 90, 185, 255},
            {55, 155, 55, 255}, {72, 178, 68, 255}),
        {}, {},
        {{0, S::ESTADIO_GRANDE, {{E::Zagueiro, 380}, {E::Zagueiro, 500}, {E::Gandula, 580}}, {}},
         boss(480, S::ESTADIO_GRANDE, B::ZAGUEIRAO)},
        Backdrop::MARACANA, {}, {}, 160.5f, -1, {}, "arquibancada.ogg"};
}
// Salvador: tour pelo Pelourinho até o Elevador Lacerda, do tamanho do Rio inteiro.
StageConfig pelourinho() {
    return {"Pelourinho", CITY, R::BRASIL, W::SOL,
        pal({70, 175, 250, 255}, {255, 220, 160, 255}, {50, 125, 85, 255}, {230, 120, 80, 255},
            {150, 140, 132, 255}, {216, 205, 191, 255}),
        {}, {},
        {{0, S::FAVELA, {{E::Zagueiro, 350}, {E::Mascote, 520}}, {}},
         {420, S::FAVELA, {{E::Zagueiro, 340}, {E::Gandula, 430}, {E::Zagueiro, 570}}, {{200, P::Triplo}}},
         {860, S::FAVELA, {{E::Capoeira, 360}, {E::Zagueiro, 520, 1.2f}, {E::Gandula, 600}}, {}},
         {1340, S::FAVELA, {{E::Zagueiro, 340, 1.2f}, {E::Mascote, 450, 1.2f}, {E::Capoeira, 580}}, {{190, P::Energetico}}},
         {1800, S::FAVELA, {{E::Capoeira, 350}, {E::Capoeira, 560}, {E::Gandula, 620}}, {}},
         {2260, S::FAVELA, {{E::Mascote, 350, 1.3f}, {E::Zagueiro, 480, 1.3f}, {E::Capoeira, 600}}, {{180, P::Fogo}}, 230},
         {2720, S::FAVELA, {{E::Capoeira, 360, 1.2f}, {E::Zagueiro, 500, 1.3f}, {E::Gandula, 580}}, {{170, P::Energetico}}},
         {2920, S::FAVELA, {}, {}}},
        Backdrop::PELOURINHO,
        {{0, "LARGO DO PELOURINHO"}, {750, "LADEIRA DO CARMO"}, {1350, "LARGO DO CRUZEIRO"}, {1820, "RODA DE CAPOEIRA"},
         {2280, "TERREIRO DE JESUS"}, {2800, "PRAÇA DO ELEVADOR"}},
        {{300, 24, 0}, {690, -20, 62}, {1130, 20, 0}, {1580, -20, 66}, {2160, 26, 0}, {2610, -18, 62}, {3060, 22, 0}},
        60, 3215};
}
StageConfig fonteNova() {
    return {"Fonte Nova", STADIUM, R::BRASIL, W::SOL,
        pal({35, 95, 190, 255}, {255, 160, 100, 255}, {205, 205, 212, 255}, {40, 90, 185, 255},
            {55, 155, 55, 255}, {72, 178, 68, 255}),
        {}, {},
        {{0, S::ESTADIO_GRANDE, {{E::Zagueiro, 380, 1.2f}, {E::Zagueiro, 500, 1.2f}, {E::Gandula, 580}}, {}},
         boss(480, S::ESTADIO_GRANDE, B::DANTAO)},
        Backdrop::FONTE_NOVA, {}, {}, 160.5f, -1, {}, "arquibancada.ogg"};
}
// ------------------------------------------------------ Europa Ocidental
StageConfig metroPub() {
    return {"Metrô e Pub", CITY, R::EUROPA_OCIDENTAL, W::CHUVA,
        pal({10, 14, 32, 255}, {45, 55, 90, 255}, {28, 32, 52, 255}, {120, 55, 45, 255},
            {70, 72, 84, 255}, {95, 98, 110, 255}),
        {0.9f, 1.0f, 0.9f}, {{ZoneType::POCA, 650, 70}},
        {{0, S::METRO, {{E::Zagueiro, 360, 1.2f}, {E::Gandula, 500}}, {}},
         {440, S::PUB, {{E::Mascote, 370}, {E::Gandula, 440}, {E::Zagueiro, 560, 1.2f}}, {{220, P::Energetico}}},
         {920, S::PUB, {{E::Zagueiro, 420}}, {}, 220},
         {1400, S::TUNEL, {}, {}}}};
}
StageConfig garoa() {
    return {"Noite de Garoa", STADIUM, R::EUROPA_OCIDENTAL, W::CHUVA,
        pal({6, 10, 28, 255}, {35, 50, 92, 255}, {30, 35, 55, 255}, {55, 60, 82, 255},
            {30, 95, 52, 255}, {40, 112, 62, 255}),
        {0.85f, 1.0f, 0.85f}, {{ZoneType::POCA, 280, 70}, {ZoneType::POCA, 720, 90}},
        {{0, S::ESTADIO_CLASSICO, {{E::Zagueiro, 330}, {E::Gandula, 480}}, {{180, P::Fogo}}},
         {440, S::ESTADIO_CLASSICO, {{E::Zagueiro, 350}, {E::Zagueiro, 520}, {E::Mascote, 600}}, {}, 240},
         boss(920, S::ESTADIO_CLASSICO, B::VIKINGAO)}};
}
// ------------------------------------------------------- Europa Oriental
StageConfig pracaTrem() {
    return {"Praça Nevada e Ferrovia", CITY, R::EUROPA_ORIENTAL, W::NEVE,
        pal({120, 135, 160, 255}, {200, 208, 220, 255}, {105, 112, 128, 255}, {150, 80, 75, 255},
            {215, 222, 232, 255}, {190, 200, 215, 255}),
        {0.6f, 0.7f, 1.0f}, {{ZoneType::GELO, 520, 130}, {ZoneType::GELO, 1080, 150}},
        {{0, S::PRACA_NEVADA, {{E::Zagueiro, 350}, {E::Mascote, 520}}, {}},
         {440, S::PRACA_NEVADA, {{E::Gandula, 420}, {E::Gandula, 540}}, {{200, P::Fogo}}},
         {920, S::FERROVIA, {{E::Zagueiro, 380, 1.3f}, {E::Zagueiro, 560, 1.3f}}, {{150, P::Energetico}}, 260},
         {1400, S::TUNEL, {}, {}}}};
}
StageConfig arenaGelo() {
    return {"Arena de Gelo", STADIUM, R::EUROPA_ORIENTAL, W::NEVE,
        pal({80, 92, 115, 255}, {170, 180, 195, 255}, {120, 124, 135, 255}, {95, 98, 108, 255},
            {190, 205, 215, 255}, {165, 185, 200, 255}),
        {0.55f, 0.6f, 1.0f}, {{ZoneType::GELO, 300, 160}, {ZoneType::GELO, 760, 180}},
        {{0, S::ESTADIO_GELO, {{E::Zagueiro, 330}, {E::Mascote, 480}, {E::Gandula, 560}}, {{180, P::Triplo}}},
         {440, S::ESTADIO_GELO, {{E::Zagueiro, 340}, {E::Zagueiro, 500}, {E::Mascote, 620}}, {}, 230},
         boss(920, S::ESTADIO_GELO, B::LEVANDOGOL, P::Fogo)}};
}
// ------------------------------------------------------------- Argentina
StageConfig caminito() {
    return {"Caminito", CITY, R::ARGENTINA, W::SOL,
        pal({95, 165, 230, 255}, {200, 225, 245, 255}, {120, 140, 175, 255}, {230, 90, 60, 255},
            {140, 135, 130, 255}, {165, 160, 150, 255}),
        {}, {},
        {{0, S::CAMINITO, {{E::Zagueiro, 360, 1.2f}, {E::Mascote, 500, 1.2f}}, {}},
         {440, S::CAMINITO, {{E::Gandula, 430}, {E::Zagueiro, 540, 1.2f}, {E::Mascote, 620}}, {{230, P::Fogo}}},
         {920, S::CAMINITO, {{E::Zagueiro, 440}}, {{150, P::Energetico}}, 240},
         {1400, S::TUNEL, {}, {}}}};
}
StageConfig caldeirao() {
    return {"El Caldeirón", STADIUM, R::ARGENTINA, W::FUMACA,
        pal({30, 45, 90, 255}, {150, 180, 220, 255}, {230, 235, 245, 255}, {110, 180, 232, 255},
            {55, 135, 55, 255}, {68, 152, 66, 255}),
        {}, {},
        {{0, S::CALDEIRAO, {{E::Zagueiro, 330, 1.2f}, {E::Gandula, 470}, {E::Zagueiro, 560, 1.2f}}, {{180, P::Energetico}}},
         {440, S::CALDEIRAO, {{E::Mascote, 340, 1.3f}, {E::Gandula, 450}, {E::Zagueiro, 540, 1.3f}}, {}, 220},
         boss(920, S::CALDEIRAO, B::MESSI)}};
}
} // namespace

const BroadcastTheme& themeFor(Region r) {
    switch (r) {
    case Region::BRASIL:           return BRASIL_TV;
    case Region::EUROPA_OCIDENTAL: return OCIDENTE_TV;
    case Region::EUROPA_ORIENTAL:  return ORIENTE_TV;
    case Region::ARGENTINA:        return ARGENTINA_TV;
    }
    return BRASIL_TV;
}

const std::vector<StageConfig>& campaign() {
    static const std::vector<StageConfig> stages{
        rio(), maracana(), pelourinho(), fonteNova(), varzea(), metroPub(), garoa(),
        pracaTrem(), arenaGelo(), caminito(), caldeirao()};
    return stages;
}

const std::vector<City>& cities() {
    static const std::vector<City> all{
        {"RIO DE JANEIRO", {235, 236}, Transport::BONDINHO, "De bondinho pelo céu do Rio", "Maracanã", "Tafaréu + Davi Luizão", 0, 1},
        {"SÃO PAULO", {194, 244}, Transport::ONIBUS, "De ônibus pela avenida", "Em construção", "Surpresa", -1, -1, true},
        {"SALVADOR", {292, 115}, Transport::MOTOTAXI, "Elevador Lacerda e mototáxi", "Fonte Nova", "Didá + Dantão", 2, 3}};
    return all;
}

const char* regionName(Region r) {
    switch (r) {
    case Region::BRASIL:           return "BRASIL";
    case Region::EUROPA_OCIDENTAL: return "EUROPA OCIDENTAL";
    case Region::EUROPA_ORIENTAL:  return "EUROPA ORIENTAL";
    case Region::ARGENTINA:        return "ARGENTINA";
    }
    return "";
}

const char* bossName(BossKind b) {
    switch (b) {
    case BossKind::RAMOS:      return "SERJÃO RAMPAS";
    case BossKind::MESSI:      return "LIONEL MÉCI";
    case BossKind::FENOMENO:   return "RONALDÃO FENOMENAL";
    case BossKind::VIKINGAO:   return "HAALÃO VIKING";
    case BossKind::LEVANDOGOL: return "LEVANDOGOL";
    case BossKind::ZAGUEIRAO:  return "DAVI LUIZÃO";
    case BossKind::DANTAO:     return "DANTÃO";
    case BossKind::NENHUM:     break;
    }
    return "";
}
