#include "Audio.h"
#include <algorithm>
#include "Constants.h"
#include "Sprites.h"

namespace {
struct Def { Sfx id; const char* file; int takes; float jitter; }; // jitter: variação de altura a cada toque
constexpr Def DEFS[] = {
    {Sfx::Chute, "chute", 3, 0.04f}, {Sfx::Bomba, "bomba", 1, 0.03f}, {Sfx::Quique, "quique", 3, 0.05f},
    {Sfx::Apito, "apito", 2, 0.01f}, {Sfx::Acerto, "acerto", 3, 0.03f}, {Sfx::Bloqueio, "bloqueio", 2, 0.04f},
    {Sfx::Carrinho, "carrinho", 2, 0.05f}, {Sfx::Dano, "dano", 1, 0.03f}, {Sfx::Pulo, "pulo", 1, 0.06f},
    {Sfx::Passo, "passo", 3, 0.08f}, {Sfx::Arremesso, "arremesso", 1, 0.06f}, {Sfx::Item, "item", 1, 0},
    {Sfx::Quebra, "quebra", 2, 0.05f}, {Sfx::Torcida, "torcida", 2, 0.02f}, {Sfx::Vitoria, "vitoria", 1, 0},
    {Sfx::Motor, "motor", 1, 0}, {Sfx::Fitinha, "fitinha", 1, 0}, {Sfx::Skate, "skate", 1, 0.06f},
    {Sfx::Recruta, "recruta", 1, 0}, {Sfx::Ronda, "ronda", 1, 0.02f}, {Sfx::Menu, "menu", 1, 0},
    {Sfx::Confirma, "confirma", 1, 0}, {Sfx::Alerta, "alerta", 1, 0},
    {Sfx::BerimbauGrave, "berimbau_grave", 1, 0},
    {Sfx::BerimbauAgudo, "berimbau_agudo", 1, 0}, {Sfx::BerimbauChiado, "berimbau_chiado", 1, 0},
    {Sfx::Surdo, "surdo", 1, 0}, {Sfx::Caixa, "caixa", 1, 0.02f}};
static_assert(sizeof(DEFS) / sizeof(DEFS[0]) == static_cast<int>(Sfx::COUNT), "todo Sfx precisa de um arquivo");
constexpr const char* TRACKS[] = {"copacabana.ogg", "mar.ogg", "arquibancada.ogg"};
} // namespace

void Audio::init() {
    SetAudioStreamBufferSizeDefault(8192); // trilha não falha se um quadro demorar
    InitAudioDevice();
    ready_ = IsAudioDeviceReady() && sprites::ready();
    if (!ready_) return; // sem placa de som ou sem assets o jogo segue mudo
    for (const Def& d : DEFS) {
        Bank& b = banks_[static_cast<int>(d.id)];
        for (int k = 1; k <= d.takes; ++k) {
            const Sound s = LoadSound(sprites::assetPath(TextFormat("sons/%s%s.wav", d.file, d.takes > 1 ? TextFormat("%d", k) : "")).c_str());
            if (IsSoundValid(s)) b.takes.push_back(s);
        }
        b.voices = b.takes;
        for (const Sound& s : b.takes) b.voices.push_back(LoadSoundAlias(s));
    }
    for (const char* file : TRACKS) {
        Track t{file, LoadMusicStream(sprites::assetPath(std::string("musica/") + file).c_str())};
        t.stream.looping = true;
        if (IsMusicValid(t.stream)) tracks_.push_back(t);
    }
}

void Audio::shutdown() {
    if (IsAudioDeviceReady()) {
        for (Bank& b : banks_) {
            for (std::size_t i = b.takes.size(); i < b.voices.size(); ++i) UnloadSoundAlias(b.voices[i]);
            for (const Sound& s : b.takes) UnloadSound(s);
            b = {};
        }
        for (Track& t : tracks_) UnloadMusicStream(t.stream);
        tracks_.clear();
        CloseAudioDevice();
    }
    ready_ = false;
}

void Audio::play(Sfx s, int combo) {
    Bank& b = banks_[static_cast<int>(s)];
    if (!ready_ || muted_ || b.voices.empty()) return;
    const Sound& voice = b.voices[b.next++ % b.voices.size()];
    const float jitter = DEFS[static_cast<int>(s)].jitter;
    const float rise = s == Sfx::Acerto ? 0.03f * static_cast<float>(std::clamp(combo, 0, 10)) : 0.0f;
    SetSoundPitch(voice, 1.0f + rise + jitter * static_cast<float>(GetRandomValue(-100, 100)) / 100.0f);
    PlaySound(voice);
}

void Audio::scene(const char* music, const char* ambience, bool paused, float dt) {
    if (!ready_) return;
    for (Track& t : tracks_) {
        const bool isMusic = music && t.file == music, isAmbience = ambience && t.file == ambience;
        const float full = isMusic ? cfg::MUSIC_VOLUME : isAmbience ? cfg::AMBIENCE_VOLUME : 0.0f;
        const float target = paused ? full * 0.4f : full;
        if (target > 0 && !IsMusicStreamPlaying(t.stream)) { // entra do começo, na hora em que o craque chega
            t.volume = isMusic ? target : 0.0f;
            PlayMusicStream(t.stream);
        }
        const float step = dt * (isMusic ? cfg::MUSIC_VOLUME : cfg::AMBIENCE_VOLUME) / cfg::MUSIC_FADE;
        t.volume += std::clamp(target - t.volume, -step, step);
        SetMusicVolume(t.stream, t.volume);
        if (t.volume <= 0 && target <= 0) StopMusicStream(t.stream);
        else UpdateMusicStream(t.stream);
    }
}

void Audio::toggleMute() {
    muted_ = !muted_;
    if (ready_) SetMasterVolume(muted_ ? 0.0f : 1.0f);
}
