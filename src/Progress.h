#pragma once
#include <array>

// Medalhas e recordes por cidade, salvos em campanha.txt ao lado do executável.
enum class Medal { Nenhuma, Bronze, Prata, Ouro };

class Progress {
public:
    static constexpr int CITIES = 3;
    static constexpr int GOLD_HITS = 3, SILVER_HITS = 7; // danos sofridos na cidade inteira

    static Medal medalFor(int hits) { return hits <= GOLD_HITS ? Medal::Ouro : hits <= SILVER_HITS ? Medal::Prata : Medal::Bronze; }
    void load();
    bool finish(int city, int hits, int score); // guarda o melhor; true se bateu o recorde
    Medal medal(int city) const { return static_cast<Medal>(data_[city].medal); }
    int record(int city) const { return data_[city].score; }

private:
    struct Entry { int medal = 0, score = 0; };
    std::array<Entry, CITIES> data_{};
};
