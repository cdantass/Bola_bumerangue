#pragma once
// Fases orientadas a dados: adicionar estádio = adicionar um preset em StageData.cpp.
#include <vector>
#include "raylib.h"
#include "Constants.h"
#include "Enemy.h"   // EnemyType

enum class PowerType { Fogo, Triplo, Energetico };

enum class Region    { BRASIL, EUROPA_OCIDENTAL, EUROPA_ORIENTAL, ARGENTINA };
enum class StageType { STADIUM, CITY_TRANSITION };
enum class Weather   { SOL, CHUVA, NEVE, FUMACA };
enum class Scenery   { VARZEA, FAVELA, ORLA, TUNEL, ESTADIO_GRANDE, ESTADIO_CLASSICO,
                       METRO, PUB, PRACA_NEVADA, FERROVIA, ESTADIO_GELO, CAMINITO, CALDEIRAO };
enum class ZoneType  { GELO, POCA, MORRINHO };
enum class BossKind  { NENHUM, RAMOS, MESSI, FENOMENO, VIKINGAO, LEVANDOGOL, ZAGUEIRAO, DANTAO };
inline bool guarded(BossKind b) { return b == BossKind::ZAGUEIRAO || b == BossKind::DANTAO; } // zagueiro com goleiro
enum class Backdrop  { NENHUM, RIO, MARACANA, PELOURINHO, FONTE_NOVA };       // cenário pintado (Backdrop.cpp)
enum class Transport { BONDINHO, ONIBUS, MOTOTAXI };

struct ScreenFilter {
    Color tint;            // cor por cima da tela (alpha = intensidade)
    float vignette;        // 0..1, escurece as bordas
    float desaturation;    // 0..1 (precisa de um shader pequeno)
    float lensDrops;       // 0..1, gotas na "lente"
    float scanlines;       // 0..1
    float noise;           // 0..1
};

struct BroadcastTheme {
    const char* channel;   // emissora fictícia
    const char* liveLabel; // "AO VIVO", "LIVE", "EN VIVO"
    const char* goalText;
    Color primary, secondary, text, accent;
    ScreenFilter filter;
    float shakeMult;
    bool  comboPulse;      // placar pulsa quando o combo sobe
    float goalStinger;     // duração da vinheta de gol, em segundos
};

struct StagePalette { Color skyTop, skyBottom, farLayer, midLayer, ground, groundAlt; };

// Multiplicadores sobre os valores de Constants.h (1.0 = normal).
struct Physics {
    float playerTraction = 1.0f; // <1 escorrega (gelo)
    float ballFriction   = 1.0f; // >1 a bola para antes
    float ballBounce     = 1.0f;
};

// Trecho do chão com física própria; x relativo ao início da fase.
struct Zone { ZoneType type; float x, width; };

struct SpawnDef { EnemyType type; float offset; float speed = 1.0f; }; // offset >= 480 entra pela direita
struct CrateDef { float offset; PowerType drop; };

struct ArenaDef {
    float camX;                  // onde a câmera trava
    Scenery scenery;
    std::vector<SpawnDef> spawns;
    std::vector<CrateDef> crates;
    float cageOffset = -1;       // < 0 = sem NPC Técnico
    BossKind miniBoss = BossKind::NENHUM;
    BossKind boss     = BossKind::NENHUM;
};

struct Charm { float x, z, height; };     // fitinha escondida na fase
struct Area { float x; const char* name; const char* music = nullptr; const char* ambience = nullptr; }; // nome no HUD e som a partir de x
struct Family { float x; int parent, kid; };  // família olhando o jogo na areia: linha em rio_povo e número da criança

struct StageConfig {
    const char* name;
    StageType type;              // STADIUM: trave + boss. CITY_TRANSITION: portão/túnel.
    Region region;               // define o BroadcastTheme
    Weather weather;
    StagePalette palette;
    Physics physics;
    std::vector<Zone> zones;
    std::vector<ArenaDef> arenas;
    Backdrop backdrop = Backdrop::NENHUM;
    std::vector<Area> areas = {};
    std::vector<Charm> charms = {};
    float startX = 60;           // onde o craque começa
    float exitX = -1;            // onde a cidade termina; < 0 = perto do fim da última arena
    std::vector<Family> families = {};
    const char* ambience = nullptr; // som de fundo em assets/musica

    float width() const { return arenas.back().camX + cfg::LOGICAL_W; }
};

// Cidade do mapa: as fases dela vão de firstStage a lastStage em campaign().
struct City {
    const char* name;
    Vector2 pin;                 // posição em assets/mapa.png
    Transport transport;
    const char* ride;
    const char* stadium;
    const char* boss;
    int firstStage = -1, lastStage = -1;
    bool labelLeft = false;      // nome à esquerda do marcador
    bool open() const { return firstStage >= 0; }
};
const std::vector<City>& cities();

const BroadcastTheme& themeFor(Region r);
const std::vector<StageConfig>& campaign(); // fases em ordem de jogo
const char* regionName(Region r);
const char* bossName(BossKind b);
