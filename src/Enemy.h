#pragma once
#include <algorithm>
#include <array>
#include <cstddef>
#include <string>
#include "raylib.h"
#include "Constants.h"

enum class HitResult { Ignored, Blocked, Damaged };

enum class ShotKind { Bola, Cone, Garrafa, Coco };

struct Shot {
    Vector2 pos, vel;
    float z = 0, vz = 0;  // profundidade
    float targetZ = 0;
    bool  lob = false;    // trajetória em arco (com marcação no chão)
    float targetX = 0;
    bool  flat = false;   // chute reto, sem gravidade
    bool  alive = true;
    ShotKind kind = ShotKind::Bola;
    static constexpr float RADIUS = 6.0f;
};

// Anda em profundidade até 'alvo' com velocidade limitada, sem sair da faixa do chão.
float approachZ(float z, float alvo, float passo);

// Base de tudo que a bola pode acertar (inimigos, mini-boss e boss).
class Actor {
public:
    virtual ~Actor() = default;
    virtual Rectangle bounds() const { return {pos.x - width / 2, pos.y - height, width, height}; }
    HitResult takeHit(int dmg, unsigned attackId, float dirX);
    bool alive() const { return hp > 0; }

    Vector2 pos{0, cfg::GROUND_Y}; // centro dos pés
    float z = 0;                   // profundidade: negativo = fundo
    float width = 18, height = 46;
    int   hp = 1, maxHp = 1;
    float flash = 0;
    unsigned kickHitId = 0;        // id do chute que acertou (para o bônus ida + volta)

protected:
    virtual bool canBeDamaged(float /*dirX*/) const { return true; }
    virtual void onDamaged(float /*dirX*/) {}

private:
    // Vários ids: a bola principal e as extras não podem se "destravar" entre si.
    std::array<unsigned, 4> recent_{};
    std::size_t next_ = 0;
};

enum class EnemyType { Zagueiro, Gandula, Mascote, Capoeira,
                       Embaixador, Skatista, Surfista }; // quadra, ladeira e praia do Rio

class Enemy : public Actor {
public:
    // 'rua': folha de assets/personagens com roupa do lugar; vazio usa os zagueiros do elenco.
    Enemy(EnemyType type, float x, int athlete = 0, float speed = 1.0f, std::string rua = "");
    void update(float dt, Vector2 playerPos, float playerZ, float camX);
    void stun(float dirX);
    bool stunned() const { return stun_ > 0.0f; }
    bool harmful() const { return alive() && !stunned() && knock_ <= 0.0f && calm_ <= 0.0f && (type_ != EnemyType::Skatista || mode_ == Mode::Charge); }
    bool consumeThrow(Shot& out);
    EnemyType type() const { return type_; }
    const std::string& outfit() const { return rua_; }
    int board() const { return board_; }
    bool calm() const { return calm_ > 0; }
    // Capoeirista: devolve o chute normal de frente e fica aberto por um tempo.
    bool canReturn() const { return type_ == EnemyType::Capoeira && open_ <= 0 && !stunned() && knock_ <= 0 && mode_ != Mode::Charge; }
    void returnBall() { open_ = cfg::CAPOEIRA_GUARD; mode_ = Mode::Patrol; timer_ = 1.0f; threw_ = 0.4f; }
    Rectangle bounds() const override;
    // Surfista: a prancha segura o que vem de frente; por trás (bola voltando) ele fica exposto.
    bool shielded(float dirX) const { return type_ == EnemyType::Surfista && board_ > 0 && !stunned() && dirX * dir_ < 0; }
    bool dentBoard(int force) { board_ = std::max(0, board_ - force); return board_ == 0; } // true = quebrou
    bool consumeRoll() { const bool r = rolled_; rolled_ = false; return r; }                // skatista arrancou
    // Polícia passando: o adversário disfarça e não ataca. Retorna true quando começa a disfarçar.
    bool behave() { const bool fresh = calm_ <= 0; calm_ = 0.25f; return fresh; }
    void draw() const;

protected:
    bool canBeDamaged(float dirX) const override { return !shielded(dirX); }
    void onDamaged(float dirX) override;

private:
    enum class Mode { Patrol, Alert, Charge };
    void think(float dt, Vector2 playerPos, float playerZ, float camX);
    void updateZagueiro(float dt, float dx, float minX, float maxX);
    void updateGandula(float dt, Vector2 playerPos, float playerZ, float minX, float maxX);
    void updateMascote(float dt, float dx);
    void updateCapoeira(float dt, float dx);
    void updateEmbaixador(float dt, float dx, float playerZ, float minX, float maxX);
    void updateSkatista(float dt, float dx, float playerZ, float minX, float maxX);
    void updateSurfista(float dt, float dx);
    void drawRio() const;
    void drawCapoeira() const;
    void drawMascote(bool white) const;
    void drawPerson() const;

    EnemyType type_;
    Mode  mode_ = Mode::Patrol;
    std::string rua_;
    int   athlete_ = 0;
    float speed_ = 1.0f;
    float anchor_, stun_ = 0, knock_ = 0, knockDir_ = 0, timer_ = 0.6f, anim_ = 0, walked_ = 0, threw_ = 0, open_ = 0, calm_ = 0;
    float vx_ = 0, vy_ = 0;
    int   dir_ = -1;
    bool  throwReady_ = false, wheel_ = false, rolled_ = false;
    int   board_ = 0;
    Shot  pending_{};
};
