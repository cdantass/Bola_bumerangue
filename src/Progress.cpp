#include "Progress.h"
#include <algorithm>
#include <cstdio>
#include <string>
#include "raylib.h"

namespace {
std::string savePath() { return std::string(GetApplicationDirectory()) + "campanha.txt"; }
}

void Progress::load() {
    if (!FileExists(savePath().c_str())) return;
    char* txt = LoadFileText(savePath().c_str());
    if (!txt) return;
    const char* p = txt;
    for (auto& e : data_) {
        int medal = 0, score = 0, used = 0;
        if (std::sscanf(p, "%d %d%n", &medal, &score, &used) != 2) break; // incompleto: fica zerado
        e = {std::clamp(medal, 0, static_cast<int>(Medal::Ouro)), std::max(0, score)};
        p += used;
    }
    UnloadFileText(txt);
}

bool Progress::finish(int city, int hits, int score) {
    Entry& e = data_[city];
    const bool best = score > e.score;
    e.medal = std::max(e.medal, static_cast<int>(medalFor(hits)));
    e.score = std::max(e.score, score);
    std::string s;
    for (const auto& c : data_) s += std::to_string(c.medal) + " " + std::to_string(c.score) + "\n";
    SaveFileText(savePath().c_str(), s.data());
    return best;
}
