#include <algorithm>
#include "raylib.h"
#include "Audio.h"
#include "Backdrop.h"
#include "Constants.h"
#include "Game.h"
#include "Sprites.h"

static Input readInput() {
    Input in;
    in.left  = IsKeyDown(KEY_A) || IsKeyDown(KEY_LEFT);
    in.right = IsKeyDown(KEY_D) || IsKeyDown(KEY_RIGHT);
    in.up    = IsKeyDown(KEY_W) || IsKeyDown(KEY_UP);
    in.down  = IsKeyDown(KEY_S) || IsKeyDown(KEY_DOWN);
    in.jump     = IsKeyPressed(KEY_SPACE);
    in.jumpHeld = IsKeyDown(KEY_SPACE);
    in.kickHeld = IsKeyDown(KEY_J) || IsMouseButtonDown(MOUSE_BUTTON_LEFT);
    in.kick = IsKeyPressed(KEY_J) || IsMouseButtonPressed(MOUSE_BUTTON_LEFT);
    in.recall = IsKeyPressed(KEY_K) || IsKeyPressed(KEY_E) || IsMouseButtonPressed(MOUSE_BUTTON_RIGHT);
    in.recallHeld = IsKeyDown(KEY_K) || IsKeyDown(KEY_E) || IsMouseButtonDown(MOUSE_BUTTON_RIGHT);
    in.slide = IsKeyPressed(KEY_LEFT_SHIFT) || IsKeyPressed(KEY_RIGHT_SHIFT);
    return in;
}

static MenuInput readMenu(bool typing) {
    auto hit = [](int k) { return IsKeyPressed(k) || IsKeyPressedRepeat(k); };
    MenuInput m;
    m.dx = (hit(KEY_RIGHT) || (!typing && hit(KEY_D)) ? 1 : 0) - (hit(KEY_LEFT) || (!typing && hit(KEY_A)) ? 1 : 0);
    m.dy = (hit(KEY_DOWN) || (!typing && hit(KEY_S)) ? 1 : 0) - (hit(KEY_UP) || (!typing && hit(KEY_W)) ? 1 : 0);
    m.confirm = IsKeyPressed(KEY_ENTER) || IsKeyPressed(KEY_KP_ENTER);
    m.back = IsKeyPressed(KEY_ESCAPE);
    m.edit = IsKeyPressed(KEY_E);
    m.random = IsKeyPressed(KEY_R);
    m.erase = hit(KEY_BACKSPACE);
    m.letter = GetCharPressed();
    return m;
}

int main() {
    SetConfigFlags(FLAG_WINDOW_RESIZABLE | FLAG_VSYNC_HINT);
    InitWindow(cfg::WINDOW_W, cfg::WINDOW_H, "Bola Bumerangue - World Tour");
    SetTargetFPS(120);
    SetExitKey(KEY_NULL); // ESC pausa em vez de fechar
    Audio audio;
    audio.init();

    RenderTexture2D target = LoadRenderTexture(cfg::SCREEN_W, cfg::SCREEN_H);
    SetTextureFilter(target.texture, TEXTURE_FILTER_POINT);

    Game game;
    float accumulator = 0.0f;

    while (!WindowShouldClose()) {
        const MenuInput nav = readMenu(game.typing());
        const bool typing = game.typing();
        const Screen before = game.screen();
        game.navigate(nav);
        if (game.screen() == before) // a mesma tecla não vale em duas telas
            game.menu(IsKeyPressed(KEY_ENTER), IsKeyPressed(KEY_R),
                      IsKeyPressed(KEY_P) || IsKeyPressed(KEY_ESCAPE),
                      IsKeyPressed(KEY_F2), IsKeyPressed(KEY_F3));
        game.animate(std::min(GetFrameTime(), 0.05f));
        if (IsKeyPressed(KEY_F1)) game.toggleDebug();
        if (IsKeyPressed(KEY_F11)) ToggleBorderlessWindowed();
        if (IsKeyPressed(KEY_M) && !typing) audio.toggleMute();

        game.feedInput(readInput());
        accumulator += std::min(GetFrameTime(), 0.05f);
        while (accumulator >= cfg::FIXED_DT) {
            game.step(cfg::FIXED_DT);
            accumulator -= cfg::FIXED_DT;
        }

        for (Sfx s : game.takeSounds()) audio.play(s, game.combo().count);
        audio.scene(game.music(), game.ambience(), game.screen() != Screen::Playing, std::min(GetFrameTime(), 0.05f));

        BeginTextureMode(target);
        ClearBackground(BLACK);
        game.draw();
        EndTextureMode();

        // Escala para a janela mantendo 16:9 (letterbox).
        const float scale = std::min(static_cast<float>(GetScreenWidth()) / cfg::SCREEN_W,
                                     static_cast<float>(GetScreenHeight()) / cfg::SCREEN_H);
        const Rectangle src{0, 0, static_cast<float>(cfg::SCREEN_W),
                            -static_cast<float>(cfg::SCREEN_H)}; // textura vem invertida em Y
        const Rectangle dst{(GetScreenWidth() - cfg::SCREEN_W * scale) / 2,
                            (GetScreenHeight() - cfg::SCREEN_H * scale) / 2,
                            cfg::SCREEN_W * scale, cfg::SCREEN_H * scale};
        BeginDrawing();
        ClearBackground(BLACK);
        // A textura acumula alfa < 1 com os filtros; este modo ignora isso sobre o fundo preto.
        BeginBlendMode(BLEND_ALPHA_PREMULTIPLY);
        DrawTexturePro(target.texture, src, dst, {0, 0}, 0.0f, WHITE);
        EndBlendMode();
        EndDrawing();
    }

    sprites::unload();
    backdrop::unload();
    audio.shutdown();
    UnloadRenderTexture(target);
    CloseWindow();
    return 0;
}
