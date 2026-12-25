#pragma once

// Estado dos controles, separado da Raylib para a lógica não depender do teclado.
struct Input {
    bool left = false, right = false, up = false, down = false, kickHeld = false, jumpHeld = false, recallHeld = false;
    // "Pressed": ficam guardados até um passo de simulação consumi-los
    // (assim nenhum clique se perde durante o hitstop).
    bool jump = false, kick = false, recall = false, slide = false;

    void clearPressed() { jump = kick = recall = slide = false; }
};

// Navegação das telas de escolha e do editor de craque.
struct MenuInput {
    int  dx = 0, dy = 0;
    bool confirm = false, back = false, edit = false, random = false, erase = false;
    int  letter = 0; // código Unicode digitado
};
