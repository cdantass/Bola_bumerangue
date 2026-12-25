#pragma once
#include <array>
#include <string>
#include <vector>
#include "raylib.h"

enum class Sfx { Chute, Bomba, Quique, Apito, Acerto, Bloqueio, Carrinho, Dano, Pulo, Passo,
                 Arremesso, Item, Quebra, Torcida, Vitoria, Motor, Fitinha, Skate, Recruta, Ronda, Menu, Confirma, Alerta,
                 BerimbauGrave, BerimbauAgudo, BerimbauChiado, Surdo, Caixa, COUNT };

// Efeitos de assets/sons e trilhas de assets/musica (gerados por tools/gerar_sons.py).
class Audio {
public:
    void init();
    void shutdown();
    void play(Sfx s, int combo = 0);                       // o combo deixa a pancada mais aguda
    // Trilha e som de fundo do lugar (nullptr = nenhum): um abaixa enquanto o outro sobe.
    void scene(const char* music, const char* ambience, bool paused, float dt);
    void toggleMute();
    bool muted() const { return muted_; }

private:
    struct Bank { std::vector<Sound> takes, voices; std::size_t next = 0; }; // vozes: a mesma gravação pode soar junto
    struct Track { std::string file; Music stream; float volume = 0; };
    std::array<Bank, static_cast<int>(Sfx::COUNT)> banks_{};
    std::vector<Track> tracks_;
    bool ready_ = false, muted_ = false;
};
