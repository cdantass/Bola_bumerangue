// Desenho do cenário, HUD e telas (separado da lógica em Game.cpp).
#include "Game.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include "Backdrop.h"
#include "Scenery.h"
#include "Sprites.h"
#include "rlgl.h"

namespace {
void centered(const char* text, int y, int size, Color c) {
    const int x = (cfg::SCREEN_W - MeasureText(text, size)) / 2;
    DrawText(text, x + 1, y + 1, size, BLACK);
    DrawText(text, x, y, size, c);
}

void bar(float x, float y, float w, float h, float frac, Color fill) {
    DrawRectangleRec({x - 1, y - 1, w + 2, h + 2}, BLACK);
    DrawRectangleRec({x, y, w, h}, DARKGRAY);
    DrawRectangleRec({x, y, w * frac, h}, fill);
}

// Amplia um desenho antigo de formas simples em torno de um ponto do chão.
template <typename F> void scaled(float x, float k, F fn) {
    rlPushMatrix();
    rlTranslatef(x, cfg::GROUND_Y, 0);
    rlScalef(k, k, 1);
    rlTranslatef(-x, -cfg::GROUND_Y, 0);
    fn();
    rlPopMatrix();
}

// Desloca o desenho para a altura do chão naquele ponto, sem quebrar os pixels.
template <typename F> void lifted(float dy, F fn) {
    rlPushMatrix();
    rlTranslatef(0, std::round(dy * cfg::VIEW) / cfg::VIEW, 0);
    fn();
    rlPopMatrix();
}

float smooth(float u) { u = std::clamp(u, 0.0f, 1.0f); return u * u * (3 - 2 * u); }
} // namespace

void Game::drawBackground(float camX) const {
    if (stage().backdrop != Backdrop::NENHUM) { backdrop::draw(stage().backdrop, camX, clock_, hype_ > 0); return; }
    const auto& arenas = stage().arenas;
    const int i = camera_.arena();
    const bool hype = hype_ > 0;
    scenery::draw(arenas[i].scenery, stage().palette, camX, clock_, hype);
    // Na rolagem, o próximo cenário entra pela direita (favela -> orla -> túnel).
    if (i + 1 < static_cast<int>(arenas.size()) && arenas[i + 1].scenery != arenas[i].scenery) {
        const int edge = static_cast<int>(arenas[i + 1].camX - camX);
        if (edge < cfg::LOGICAL_W) {
            BeginScissorMode(static_cast<int>(edge * cfg::VIEW), 0, cfg::SCREEN_W, cfg::SCREEN_H); // em pixels
            scenery::draw(arenas[i + 1].scenery, stage().palette, camX, clock_, hype);
            EndScissorMode();
            DrawRectangle(edge - 4, 100, 8, 132, {60, 55, 55, 255});
        }
    }
    scenery::zones(stage(), camX);
}

void Game::drawProps() const {
    const float gy = cfg::GROUND_Y;

    const bool city = stage().type == StageType::CITY_TRANSITION;
    // Estádio termina em trave; cidade termina em um portão/túnel.
    const float gx = stage().width() - 36;
    if (stage().backdrop != Backdrop::NENHUM) {
        // gol e estação já estão pintados no cenário
    } else if (city) {
        const float door = stage().arenas.back().camX + 410;
        DrawRectangleRec({door - 10, gy - 96, 90, 96}, {70, 70, 80, 255});
        DrawCircleSector({door + 35, gy - 50}, 34, 180, 360, 24, BLACK);
        DrawRectangleRec({door + 1, gy - 50, 68, 50}, BLACK);
        const char* to = campaign()[stage_ + 1].name;
        sprites::text(to, door + 35, gy - 110, 10, WHITE);
    } else scaled(gx + 34, 1.35f, [&] {
    for (int i = 0; i <= 6; ++i) DrawLineV({gx, gy - 70 + i * 11.6f}, {gx + 34, gy - 58 + i * 9.6f}, LIGHTGRAY);
    for (int i = 0; i <= 4; ++i) DrawLineV({gx + i * 8.5f, gy - 70 + i * 3.0f}, {gx + i * 8.5f, gy}, LIGHTGRAY);
    DrawRectangleRec({gx - 3, gy - 72, 4, 72}, WHITE);
    DrawRectangleRec({gx - 3, gy - 74, 38, 4}, WHITE);
    });

    if (cage_.present) lifted(lift(cage_.x, 0), [&] {
        const float x = cage_.x;
        if (!cage_.open) sprites::text("SOCORRO!", x, gy - 92, 10, WHITE);
        scaled(x, 1.7f, [&] {
        if (!cage_.open) {
            // Técnico preso.
            DrawRectangleRec({x - 6, gy - 22, 12, 22}, DARKGREEN);
            DrawCircleV({x, gy - 27}, 6, {230, 180, 140, 255});
            DrawRectangleRec({x - 6, gy - 34, 12, 4}, RED);
            for (int i = 0; i <= 6; ++i) DrawRectangleRec({x - 19 + i * 6.0f, gy - 40, 2, 40}, GRAY);
            DrawRectangleRec({x - 20, gy - 43, 40, 4}, DARKGRAY);
        } else {
            DrawRectangleRec({x - 20, gy - 4, 40, 4}, DARKGRAY); // gaiola quebrada
            DrawRectangleRec({x - 19, gy - 14, 2, 10}, GRAY);
            DrawRectangleRec({x + 17, gy - 9, 2, 6}, GRAY);
        }
        });
    });
    if (tech_.running) lifted(lift(tech_.pos.x, 0), [&] {
        const float x = tech_.pos.x;
        const float step = tech_.time > 0.6f ? std::sin(tech_.time * 22) * 3 : 0;
        scaled(x, 1.7f, [&] {
        DrawRectangleRec({x - 5 + step, gy - 8, 4, 8}, BLACK);
        DrawRectangleRec({x + 1 - step, gy - 8, 4, 8}, BLACK);
        DrawRectangleRec({x - 6, gy - 22, 12, 15}, DARKGREEN);
        DrawCircleV({x, gy - 27}, 6, {230, 180, 140, 255});
        DrawRectangleRec({x - 6, gy - 34, 12, 4}, RED);
        });
        sprites::text("VALEU!", x, gy - 76, 10, WHITE);
    });
}

void Game::drawCrate(const Crate& c) const {
    const float gy = cfg::GROUND_Y;
    DrawRectangleRec({c.x - 13, gy - 26, 26, 26}, BROWN);
    DrawRectangleLinesEx({c.x - 13, gy - 26, 26, 26}, 2, DARKBROWN);
    sprites::text("?", c.x, gy - 21, 20, YELLOW);
}

void Game::drawPower(const PowerUp& p) const {
    const Color c = p.type == PowerType::Fogo ? RED : p.type == PowerType::Triplo ? BLUE : DARKGREEN;
    const char* label = p.type == PowerType::Fogo ? "F" : p.type == PowerType::Triplo ? "3" : "E";
    sprites::shadow(p.pos.x, 9);
    DrawCircleV(p.pos, 10 + std::sin(time_ * 8), Fade(c, 0.45f));
    DrawCircleV(p.pos, 7, c);
    sprites::text(label, p.pos.x, p.pos.y - 4, 10, WHITE);
}

// Laço de fita colorida balançando ao vento.
void Game::drawCharm(const Charm& c) const {
    const float y = cfg::GROUND_Y - 22 - c.height + std::sin(clock_ * 4 + c.x) * 2, sway = std::sin(clock_ * 6 + c.x) * 3;
    sprites::shadow(c.x, 7);
    DrawCircleV({c.x, y}, 10 + std::sin(clock_ * 8), Fade(YELLOW, 0.3f));
    DrawLineEx({c.x, y}, {c.x - 5 + sway, y + 16}, 4, {240, 70, 60, 255});
    DrawLineEx({c.x, y}, {c.x + 5 + sway, y + 14}, 4, {47, 134, 224, 255});
    DrawEllipse(static_cast<int>(c.x - 5), static_cast<int>(y - 2), 5, 3, {255, 210, 31, 255});
    DrawEllipse(static_cast<int>(c.x + 5), static_cast<int>(y - 2), 5, 3, {47, 174, 90, 255});
    DrawCircleV({c.x, y - 1}, 2.5f, RAYWHITE);
}

// Cones, garrafas e passes do chefe, com a marca de onde vão cair.
void Game::drawHazard(const Shot& h) const {
    if (h.lob || h.kind != ShotKind::Bola)
        DrawEllipseLines(static_cast<int>(h.targetX), static_cast<int>(cfg::GROUND_Y + h.targetZ - h.z), 13, 5, RED);
    sprites::shadow(h.pos.x, 7);
    if (h.kind == ShotKind::Cone) {
        DrawTriangle({h.pos.x, h.pos.y - 8}, {h.pos.x - 6, h.pos.y + 5}, {h.pos.x + 6, h.pos.y + 5}, ORANGE);
        DrawRectangleRec({h.pos.x - 3, h.pos.y - 1, 6, 2}, WHITE);
    } else if (h.kind == ShotKind::Garrafa) {
        DrawRectangleRec({h.pos.x - 3, h.pos.y - 4, 6, 10}, DARKGREEN);
        DrawRectangleRec({h.pos.x - 1, h.pos.y - 8, 3, 4}, LIME);
    } else if (h.kind == ShotKind::Coco) {
        DrawCircleV(h.pos, 7, {26, 84, 46, 255});
        DrawCircleV(h.pos, 5.5f, {84, 184, 84, 255});
        DrawCircleV({h.pos.x - 2, h.pos.y - 2}, 1.5f, {206, 246, 180, 255});
    } else if (h.flat) {
        for (int i = 1; i < 4; ++i) DrawCircleV({h.pos.x - (h.vel.x > 0 ? 7.0f : -7.0f) * i, h.pos.y}, 6.0f - i, Fade(ORANGE, 0.5f - i * 0.12f));
        sprites::ball(h.pos, time_ * 14);
    } else {
        DrawCircleV(h.pos, Shot::RADIUS, ORANGE);
        DrawCircleV(h.pos, 3, MAROON);
    }
}

// Quadriciclo da polícia no calçadão, sempre atrás da faixa de jogo.
void Game::drawPatrol() const {
    if (!patrol_.on) return;
    lifted(lift(patrol_.x, -30), [&] {
        sprites::shadow(patrol_.x, 34);
        sprites::draw(sprites::rua("rio_itens"), 1, static_cast<int>(clock_ * 6) % 2, {patrol_.x, cfg::GROUND_Y}, patrol_.dir);
    });
}

// Gol do duelo final: a metade da frente cobre quem está dentro dele.
void Game::drawGoal(bool front) const {
    const Texture2D t = backdrop::texture("rio/gol.png");
    const float w = t.width / 2.0f, h = static_cast<float>(t.height);
    DrawTexturePro(t, {front ? w : 0, 0, w, h},
                   {stage().arenas.back().camX + 564 / cfg::VIEW, 157 / cfg::VIEW, w / cfg::VIEW, h / cfg::VIEW}, {0, 0}, 0, WHITE);
}

// Tudo que pisa no chão, do fundo para a frente: quem está mais perto cobre quem está longe.
void Game::drawEntities() const {
    struct Item { float x, z; std::function<void()> draw; };
    std::vector<Item> items;
    for (const auto& c : crates_) if (c.intact) items.push_back({c.x, c.z, [&] { drawCrate(c); }});
    for (const auto& p : powers_) items.push_back({p.pos.x, p.z, [&] { drawPower(p); }});
    for (const auto& c : charms_) items.push_back({c.x, c.z, [&] { drawCharm(c); }});
    for (const auto& h : hazards_) items.push_back({h.pos.x, h.z, [&] { drawHazard(h); }});
    for (const auto& b : extras_) items.push_back({b.pos.x, b.z, [&] {
        sprites::shadow(b.pos.x, 6);
        DrawCircleV(b.pos, cfg::BALL_RADIUS, Fade(SKYBLUE, 0.45f));
        DrawCircleV(b.pos, cfg::BALL_RADIUS - 1.5f, RAYWHITE);
    }});
    for (const auto& k : kids_)
        if (std::fabs(k.pos.x - camera_.x() - cfg::LOGICAL_W / 2.0f) < 300) items.push_back({k.pos.x, k.z, [&] { k.draw(); }});
    for (const auto& e : enemies_) items.push_back({e.pos.x, e.z, [&] { e.draw(); }});
    if (mini_ && mini_->alive()) items.push_back({mini_->pos.x, mini_->z, [&] { mini_->draw(); }});
    if (boss_ && boss_->alive()) {
        items.push_back({boss_->pos.x, boss_->z, [&] { boss_->draw(); }});
        for (const auto& s : boss_->shots()) items.push_back({s.pos.x, s.z, [&] { drawHazard(s); }});
    }
    if (keeper_) items.push_back({keeper_->pos.x, keeper_->z, [&] { keeper_->draw(); }});
    items.push_back({player_.position().x, player_.z(), [&] { player_.draw(); }});
    items.push_back({ball_.position().x, ball_.z() + 0.1f, [&] { ball_.draw(); }});
    std::stable_sort(items.begin(), items.end(), [](const Item& a, const Item& b) { return a.z < b.z; });
    if (keeper_) drawGoal(false);
    for (const Item& i : items) lifted(lift(i.x, i.z), i.draw);
    if (keeper_) drawGoal(true);
}

// Primeira quadra: ensina os controles sem parar o jogo.
void Game::drawHints() const {
    if (intro_ > 0) return;
    const char* rio[] = {"W/S (ou cima/baixo): andar para o fundo e para a frente", "J: chutar    segure J: BOMBA    J no alto do pulo: BICICLETA",
                         "K: puxar a bola de volta (ela acerta quem estiver no caminho)"};
    const char* pelo[] = {"Ache as 7 fitinhas do tour: o pedido vale vida e bola de fogo", "Algumas fitinhas estão no alto: pule!"};
    const char* capoeira[] = {"O capoeirista devolve o chute normal! Use BOMBA, bicicleta ou carrinho",
                              "Depois de devolver a bola, ele fica aberto: chute de novo"};
    const char* court[] = {"O embaixador chuta reto: troque de linha (W/S), pule ou rebata"};
    const char* hill[] = {"Skatistas descem embalados: troque de linha ou pule por cima"};
    const char* beach[] = {"Apareceu o ! na criança? Saia de perto ou ela toma a bola por 4 s",
                           "A prancha segura o chute: use BOMBA, carrinho ou a volta da bola",
                           "Bolada ou carrinho no público? A polícia chama a atenção!"};
    const char* final[] = {"Faça gols para cansar o goleiro: chute longe dele, com W/S na diagonal",
                           "O zagueiro trava o chute: troque de linha, dê carrinho ou solte a BOMBA",
                           "A BOMBA derruba o goleiro e deixa o gol aberto. K traz a bola de volta"};
    const int k = static_cast<int>(time_ / 4);
    const char* tip = nullptr;
    if (stage().backdrop == Backdrop::RIO && camera_.arena() == 0) tip = rio[k % 3];
    if (stage().backdrop == Backdrop::RIO && !arenaClear()) {
        if (camera_.arena() == 1) tip = court[0];
        if (camera_.arena() == 2) tip = hill[0];
        if (camera_.arena() == 3) tip = beach[k % 3];
    }
    if (stage().backdrop == Backdrop::PELOURINHO && camera_.arena() == 0) tip = pelo[k % 2];
    if (stage().backdrop == Backdrop::PELOURINHO && camera_.arena() == 2 && !arenaClear()) tip = capoeira[k % 2];
    if (duel() && !keeper_->tired()) tip = final[k % 3];
    if (!tip) return;
    const int w = MeasureText(tip, 10) + 20;
    DrawRectangle((cfg::SCREEN_W - w) / 2, 40, w, 18, {16, 22, 48, 220});
    centered(tip, 44, 10, RAYWHITE);
}

// Placar compacto à esquerda; emissora só como logo pequeno à direita.
void Game::drawHud() const {
    const BroadcastTheme& t = theme();
    const bool pulse = t.comboPulse && combo_.count >= 2 && combo_.timer > cfg::COMBO_WINDOW - 0.25f;
    const Color panel{16, 22, 48, 235};

    DrawRectangle(7, 7, 158, 19, panel);
    DrawRectangleLines(7, 7, 158, 19, pulse ? t.accent : RAYWHITE);
    for (int i = 0; i < cfg::PLAYER_MAX_LIVES; ++i) {
        const float x = 14.0f + i * 14, y = 14;
        const Color c = i < player_.lives() ? Color{240, 50, 80, 255} : Color{54, 60, 88, 255};
        DrawRectangleRec({x, y, 4, 3}, c);
        DrawRectangleRec({x + 5, y, 4, 3}, c);
        DrawRectangleRec({x, y + 2, 9, 2}, c);
        DrawRectangleRec({x + 1, y + 4, 7, 1}, c);
        DrawRectangleRec({x + 2, y + 5, 5, 1}, c);
        DrawRectangleRec({x + 3, y + 6, 3, 1}, c);
    }
    const BallState s = ball_.state();
    const Color ballColor = s == BallState::NO_PE ? LIME : s == BallState::VOANDO ? ORANGE
                          : s == BallState::NO_CHAO ? YELLOW : SKYBLUE;
    DrawCircle(96, 16, 6, ballColor);
    DrawCircle(96, 16, 4, ball_.onFire() ? ORANGE : RAYWHITE);
    DrawText(TextFormat("%06d", combo_.score), 112, 12, 10, RAYWHITE);

    const int w = MeasureText(t.channel, 10) + 24;
    DrawRectangle(cfg::SCREEN_W - w - 7, 7, w, 15, panel);
    DrawRectangle(cfg::SCREEN_W - w - 3, 11, 9, 7, t.secondary);
    DrawRectangle(cfg::SCREEN_W - w, 13, 3, 3, t.primary);
    DrawText(t.channel, cfg::SCREEN_W - w + 10, 10, 10, WHITE);

    // Power-ups ativos.
    float px = 178;
    auto power = [&](const char* name, float frac, Color col) {
        DrawText(name, static_cast<int>(px) + 1, 9, 10, BLACK);
        DrawText(name, static_cast<int>(px), 8, 10, RAYWHITE);
        bar(px, 20, 50, 4, frac, col);
        px += 64;
    };
    if (ball_.onFire()) power("FOGO", ball_.fireTime() / cfg::FIRE_DURATION, ORANGE);
    if (tripleTime_ > 0) power("TRIPLO", tripleTime_ / cfg::TRIPLE_DURATION, SKYBLUE);
    if (player_.boostTime() > 0) power("TURBO", player_.boostTime() / cfg::BOOST_DURATION, LIME);

    if (!stage().charms.empty()) {
        const char* txt = TextFormat("FITINHAS %d/%d", charmsFound_, static_cast<int>(stage().charms.size()));
        const int cw = MeasureText(txt, 10);
        DrawRectangle(cfg::SCREEN_W - cw - 19, 26, cw + 12, 15, panel);
        DrawText(txt, cfg::SCREEN_W - cw - 13, 29, 10, charms_.empty() ? LIME : YELLOW);
    }

    if (combo_.count >= 2) {
        const int size = combo_.timer > cfg::COMBO_WINDOW - 0.15f ? 20 : 10;
        const char* txt = TextFormat("COMBO %d  x%d", combo_.count, combo_.multiplier());
        DrawText(txt, 10, 33, size, BLACK);
        DrawText(txt, 9, 32, size, YELLOW);
        bar(9, 54, 70, 2, combo_.timer / cfg::COMBO_WINDOW, ORANGE);
    }

    const bool miniOn = mini_ && mini_->alive();
    const bool bossOn = fighting() && !(keeper_ && !keeper_->alive());
    if (miniOn || bossOn) {
        const Actor& a = miniOn ? static_cast<const Actor&>(*mini_) : keeper_ ? static_cast<const Actor&>(*keeper_) : static_cast<const Actor&>(*boss_);
        const char* name = !miniOn && keeper_ ? keeper_->name() : bossName(miniOn ? BossKind::RAMOS : boss_->kind());
        centered(bossOn && boss_->phase2() ? TextFormat("%s - FASE 2", name) : name, 330, 10, RAYWHITE);
        bar(170, 344, 300, 7, static_cast<float>(a.hp) / a.maxHp, a.flash > 0 ? WHITE : (miniOn ? PURPLE : RED));
    } else { // progresso até o gol / portão
        const float frac = player_.position().x / stage().width();
        bar(240, 350, 160, 2, frac, t.secondary);
        DrawCircle(240 + static_cast<int>(160 * frac), 351, 3, t.accent);
        centered(areaName(), 336, 10, Fade(RAYWHITE, 0.85f));
    }

    const bool gateAhead = stage().type == StageType::CITY_TRANSITION && camera_.lastArena();
    if (arenaClear() && (!camera_.lastArena() || gateAhead)) {
        if (ball_.held()) {}
        else if (ball_.state() != BallState::NO_PE) centered("PEGUE A BOLA!  (K)", 84, 10, YELLOW);
        else if (static_cast<int>(clock_ * 4) % 2 == 0) {
            DrawText("VAI!", 546, 106, 30, BLACK);
            DrawText("VAI!", 544, 104, 30, YELLOW);
            DrawTriangle({610, 108}, {610, 130}, {630, 119}, YELLOW);
        }
    }
}

// Cartões da transmissão: abertura de fase e vinheta de gol.
void Game::drawCards() const {
    const BroadcastTheme& t = theme();
    if (intro_ > 0) {
        const float slide = intro_ > 2.2f ? (intro_ - 2.2f) * 900 : 0;
        DrawRectangle(static_cast<int>(-slide), 88, 340, 26, t.primary);
        DrawRectangle(static_cast<int>(-slide), 114, 270, 16, t.secondary);
        DrawText(stage().name, static_cast<int>(12 - slide), 92, 20, t.text);
        DrawText(regionName(stage().region), static_cast<int>(12 - slide), 117, 10, BLACK);
    }
    if (bossDown_ && victoryDelay_ < t.goalStinger * 0.6f) {
        const float k = victoryDelay_ / (t.goalStinger * 0.6f);
        for (int i = 0; i < 3; ++i) {
            const float x = -260 + k * 1160 - i * 80;
            const Color col = i == 0 ? t.primary : i == 1 ? t.secondary : t.accent;
            DrawTriangle({x + 80, 0}, {x, 360}, {x + 58, 360}, col);
            DrawTriangle({x + 80, 0}, {x + 58, 360}, {x + 138, 0}, col);
        }
    }
}

void Game::drawOverlay() const {
    if (screen_ == Screen::Playing) return;
    DrawRectangle(0, 0, cfg::SCREEN_W, cfg::SCREEN_H, Fade(BLACK, screen_ == Screen::Title ? 0.45f : 0.7f));
    switch (screen_) {
    case Screen::Title:
        centered("BOLA BUMERANGUE", 82, 40, YELLOW);
        centered("WORLD TOUR", 128, 20, RAYWHITE);
        centered("Setas/WASD mover    Espaço pular    J chutar    K puxar    Shift carrinho", 210, 10, RAYWHITE);
        centered("P/ESC pausa    M som    F11 tela cheia", 226, 10, RAYWHITE);
        if (static_cast<int>(clock_ * 2) % 2 == 0) centered("Pressione ENTER", 268, 20, LIME);
        if (!sprites::ready()) centered("Pasta assets não encontrada: rode o jogo de dentro do projeto", 330, 10, RED);
        break;
    case Screen::Paused:
        centered("PAUSA", 110, 40, RAYWHITE);
        centered("Setas/WASD mover (cima/baixo: fundo e frente)    Espaço pular    Shift carrinho", 176, 10, RAYWHITE);
        centered("J chutar (segure: BOMBA; no alto do pulo: BICICLETA)    K/E puxar a bola", 192, 10, RAYWHITE);
        centered("P/ESC voltar    R recomeçar    BACKSPACE mapa    M som    F11 tela cheia", 224, 10, LIGHTGRAY);
        break;
    case Screen::GameOver:
        centered("CARTÃO VERMELHO!", 126, 40, RED);
        centered("ENTER: continuar desta arena      R: do início      BACKSPACE: mapa", 196, 10, RAYWHITE);
        break;
    case Screen::StageClear: {
        if (cityFinal()) { drawCityResult(); break; }
        const StageConfig& next = campaign()[stage_ + 1];
        centered(theme().goalText, 76, 50, theme().accent);
        centered(TextFormat("%s conquistado!", stage().name), 140, 10, RAYWHITE);
        centered("PRÓXIMA PARADA", 182, 10, LIGHTGRAY);
        centered(next.name, 200, 20, themeFor(next.region).secondary);
        centered(regionName(next.region), 228, 10, RAYWHITE);
        centered("ENTER para seguir (+1 vida)", 278, 10, LIME);
        break;
    }
    case Screen::Victory:
        centered("CAMPEÃO DO MUNDO!", 104, 40, YELLOW);
        centered("Você venceu o World Tour!", 162, 10, RAYWHITE);
        centered(TextFormat("Pontos: %d    Melhor combo: %d", combo_.score, combo_.best), 184, 10, ORANGE);
        centered("ENTER para jogar de novo", 232, 10, LIME);
        break;
    default: break;
    }
}

// Escolha: os quatro craques e, no fim, o personagem do usuário.
void Game::drawSelect() const {
    DrawRectangle(0, 0, cfg::SCREEN_W, cfg::SCREEN_H, {8, 60, 48, 255});
    for (int i = 0; i < 8; ++i) DrawRectangle(i * 80, 0, 40, cfg::SCREEN_H, {10, 70, 55, 255});
    centered("ESCOLHA SEU CRAQUE", 22, 30, YELLOW);

    const int n = pickCount(), step = 122;
    for (int i = 0; i < n; ++i) {
        const int cx = cfg::SCREEN_W / 2 + (i * 2 - (n - 1)) * step / 2;
        const bool on = i == pick_, empty = i + 1 == n && !creator_.exists();
        DrawRectangle(cx - 57, 78, 114, 184, on ? Color{250, 208, 40, 255} : Color{6, 40, 34, 255});
        DrawRectangle(cx - 54, 81, 108, 178, on ? Color{30, 128, 98, 255} : Color{16, 92, 74, 255});
        DrawEllipse(cx, 236, 34, 6, {5, 36, 30, 255});
        if (empty) {
            DrawText("+", cx - MeasureText("+", 60) / 2, 138, 60, on ? YELLOW : Color{120, 190, 160, 255});
        } else {
            const Look l = pickLook(i);
            const Texture2D t = sprites::craque(l, false, true);
            // O escolhido corre e depois mostra a comemoração dele.
            const float c = std::fmod(pickTime_, 4.0f);
            if (on && c > 0.9f) sprites::drawUi(t, sprites::FESTAS + static_cast<int>(l.festa), sprites::quadroFesta(l.festa, c - 0.9f), cx, 236);
            else if (on) sprites::drawUi(t, sprites::CORRIDA, static_cast<int>(c * 14) % 10, cx, 236);
            else sprites::drawUi(t, sprites::PARADO, static_cast<int>(clock_ * 7 + i) % 6, cx, 236);
        }
        if (i + 1 == n) DrawText("SEU CRAQUE", cx - MeasureText("SEU CRAQUE", 10) / 2, 88, 10, on ? YELLOW : RAYWHITE);
    }
    const bool blank = customPicked() && !creator_.exists();
    centered(blank ? "CRIAR CRAQUE" : pickLook(pick_).name.c_str(), 274, 20, RAYWHITE);
    centered(blank ? "Monte o rosto, o uniforme e a comemoração" : customPicked() ? "ENTER jogar    E editar    A/D trocar    ESC voltar"
                   : "ENTER jogar    A/D trocar    ESC voltar", 304, 10, {190, 230, 210, 255});
    if (blank) centered("ENTER criar    A/D trocar    ESC voltar", 320, 10, {190, 230, 210, 255});
}

float Game::celebrationZoom() const {
    if (!player_.celebrating()) return 0;
    return smooth((victoryDelay_ - (leaving_ ? 0.0f : 0.9f)) / 0.45f);
}

void Game::draw() const {
    if (screen_ == Screen::Select) { drawSelect(); return; }
    if (screen_ == Screen::Create) { creator_.draw(pickTime_); return; }
    if (screen_ == Screen::Map) { drawMap(); return; }
    if (screen_ == Screen::Travel) {
        if (stage().backdrop == Backdrop::PELOURINHO) ride_.draw();
        else backdrop::travel(travel_, player_.position().x, player_.z(), camera_.x(), player_.look());
        centered("ENTER pula", 344, 10, Fade(RAYWHITE, 0.7f));
        return;
    }

    // Câmera em unidades de mundo; na comemoração ela fecha no craque até os pixels dobrarem.
    Camera2D cam{};
    cam.zoom = cfg::VIEW;

    if (screen_ == Screen::Title) { // passeio pelo Rio
        const float way = std::fmod(clock_ * 45, 5800.0f); // vai e volta
        BeginMode2D(cam);
        backdrop::draw(Backdrop::RIO, std::round((way < 2900 ? way : 5800 - way) * cfg::VIEW) / cfg::VIEW, clock_, false);
        EndMode2D();
        drawOverlay();
        return;
    }

    const float camX = std::round(camera_.x() * cfg::VIEW) / cfg::VIEW; // alinha mundo e pixels
    const float k = celebrationZoom();
    Vector2 focus{0, 0}, offset{0, 0};
    if (k > 0) {
        const float hx = player_.position().x - camX;
        cam.zoom = cfg::VIEW * (1 + k);
        const float free = hx * cfg::VIEW + (cfg::SCREEN_W / 2.0f - hx * cfg::VIEW) * k;
        focus = {hx, cfg::GROUND_Y};
        offset = {std::clamp(free, cfg::SCREEN_W - (cfg::LOGICAL_W - hx) * cam.zoom, hx * cam.zoom), // sem mostrar fora do cenário
                  cfg::SCREEN_H - (cfg::LOGICAL_H - cfg::GROUND_Y) * cam.zoom};
        offset = {std::round(offset.x), std::round(offset.y)};
    }
    cam.target = focus;
    cam.offset = offset;
    BeginMode2D(cam);
    drawBackground(camX);
    EndMode2D();

    const Vector2 shaking = camera_.shakeOffset();
    const float camY = backdrop::camY(stage().backdrop, camX);
    cam.target = {focus.x + camX, focus.y + camY};
    cam.offset = {offset.x + std::round(shaking.x), offset.y + std::round(shaking.y)};
    if (stage().backdrop == Backdrop::RIO) backdrop::waiting(camX, clock_);
    if (arrival_ > 0 && stage().backdrop == Backdrop::FONTE_NOVA) { // o mototaxista acelera e vai embora
        const float gone = 2.4f - arrival_;
        Ride::drawBike(150 + gone * gone * 190, 296, gone * 16, nullptr);
    } else if (arrival_ > 0) backdrop::cable(170, 200 - smooth(1 - arrival_ / 1.2f) * 330, nullptr);
    BeginMode2D(cam);
    drawProps();
    drawPatrol();
    for (const Family& f : stage().families)
        if (std::fabs(f.x - camX - cfg::LOGICAL_W / 2.0f) < 300) lifted(lift(f.x, kids::HOME_Z), [&] { kids::drawParent(f, clock_); });
    if (boss_ && boss_->alive()) lifted(lift(boss_->pos.x, boss_->z), [&] { boss_->drawWarnings(camera_.x()); });
    drawEntities();
    fx_.drawWorld();
    if (debug_) {
        auto box = [&](float x, float z, Rectangle r, Color c) { lifted(lift(x, z), [&] { DrawRectangleLinesEx(r, 1, c); }); };
        box(player_.position().x, player_.z(), player_.bounds(), GREEN);
        for (const auto& e : enemies_) box(e.pos.x, e.z, e.bounds(), RED);
        if (mini_) box(mini_->pos.x, mini_->z, mini_->bounds(), RED);
        if (boss_) box(boss_->pos.x, boss_->z, boss_->bounds(), RED);
        if (keeper_) box(keeper_->pos.x, keeper_->z, keeper_->bounds(), SKYBLUE);
    }
    EndMode2D();

    Camera2D screen{};
    screen.zoom = cfg::VIEW;
    BeginMode2D(screen);
    if (stage().backdrop != Backdrop::RIO) scenery::weather(stage().weather, stage().region, camX, clock_);
    scenery::filter(theme().filter, clock_);
    EndMode2D();
    if (k > 0) centered(player_.look().name.c_str(), 334, 20, YELLOW);
    else { drawHud(); drawHints(); }
    drawCards();
    if (arrival_ > 1.7f && stage().backdrop == Backdrop::FONTE_NOVA) Ride::flag(0.5f + (2.4f - arrival_) / 0.7f * 0.5f);
    if (screen_ == Screen::Playing) fx_.drawBanner();
    drawOverlay();
    if (screen_ == Screen::Victory) {
        BeginMode2D(cam);
        fx_.drawWorld();
        EndMode2D();
    }
}
