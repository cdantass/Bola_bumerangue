#pragma once
#include <array>
#include <string>
#include "Roster.h"

// Editor do craque do usuário: guarda as escolhas, monta o Look e salva em craque.txt.
class Creator {
public:
    enum Row { NOME, NUMERO, PELE, ROSTO, CABELO, COR_CABELO, OLHOS, BOCA, BARBA, ACESSORIO,
               CAMISA, LISTRAS, CALCAO, CHUTEIRA, FESTA, ROWS };

    void load();                       // lê craque.txt, se existir
    void save();
    bool exists() const { return saved_; }

    void open();                       // começa a editar (cancelar volta ao que era)
    void cancel() { *this = Creator(backup_, saved_); }
    void move(int dy) { row_ = (row_ + dy + ROWS) % ROWS; }
    void change(int dx);
    void type(int codepoint);
    void erase();
    void randomize();
    bool typing() const { return row_ == NOME; }

    Look look() const;
    void draw(float time) const;       // tela inteira, em pixels lógicos

    Creator() = default;

private:
    struct Data { std::string name = "CRAQUE"; std::array<int, ROWS> v{{0, 10, 2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 4, 0}}; };
    Creator(const Data& d, bool saved) : data_(d), saved_(saved) {}

    Data data_, backup_;
    int  row_ = 0;
    bool saved_ = false;
};
