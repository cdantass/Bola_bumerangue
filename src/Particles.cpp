#include "Particles.h"
#include <algorithm>
#include <cmath>
#include "Constants.h"
#include "Sprites.h"

namespace {
float rnd(float a, float b) { return a + (b - a) * GetRandomValue(0, 1000) / 1000.0f; }
}

void Particles::add(Particle p) {
    if (parts_.size() >= 600) return;
    p.pos.y += lift_;
    p.ground = cfg::GROUND_Y + lift_;
    parts_.push_back(p);
}

void Particles::update(float dt) {
    for (auto& p : parts_) {
        p.life -= dt;
        p.vel.y += p.gravity * dt;
        p.pos.x += p.vel.x * dt;
        p.pos.y += p.vel.y * dt;
        if (p.pos.y > p.ground && p.gravity > 0) { p.pos.y = p.ground; p.vel = {p.vel.x * 0.6f, 0}; }
    }
    for (auto& t : texts_) { t.life -= dt; t.pos.y -= 28.0f * dt; }
    parts_.erase(std::remove_if(parts_.begin(), parts_.end(), [](const Particle& p) { return p.life <= 0; }), parts_.end());
    texts_.erase(std::remove_if(texts_.begin(), texts_.end(), [](const FloatText& t) { return t.life <= 0; }), texts_.end());
    bannerTime_ = std::max(0.0f, bannerTime_ - dt);
}

void Particles::sparks(Vector2 p, Color c, int n) {
    for (int i = 0; i < n; ++i)
        add({p, {rnd(-160, 160), rnd(-170, 80)}, 0.3f, 0.3f, rnd(1.5f, 3), 300, c, Shape::Square, 0});
}

void Particles::dust(Vector2 p, float dirX, int n) {
    for (int i = 0; i < n; ++i) {
        const bool grass = GetRandomValue(0, 2) == 0;
        add({{p.x + rnd(-4, 4), p.y - 2}, {-dirX * rnd(10, 60), rnd(-70, -10)}, 0.4f, 0.4f,
             grass ? 2.0f : 3.0f, 160, grass ? Color{70, 130, 40, 255} : BEIGE,
             grass ? Shape::Square : Shape::Circle, 0});
    }
}

void Particles::smoke(Vector2 p) {
    for (int i = 0; i < 14; ++i)
        add({{p.x + rnd(-8, 8), p.y + rnd(-10, 10)}, {rnd(-35, 35), rnd(-55, -5)}, 0.6f, 0.6f,
             rnd(3, 7), -20, i % 2 ? LIGHTGRAY : GRAY, Shape::Circle, 0});
}

void Particles::debris(Vector2 p, Color c) {
    for (int i = 0; i < 18; ++i)
        add({p, {rnd(-150, 150), rnd(-230, -40)}, 0.8f, 0.8f, rnd(2, 5), 600, c, Shape::Square, 0});
}

void Particles::stars(Vector2 p) {
    for (int i = 0; i < 5; ++i)
        add({p, {rnd(-70, 70), rnd(-110, -30)}, 0.6f, 0.6f, 3, 200, YELLOW, Shape::Star, 0});
}

void Particles::confetti(float camX, int n) {
    const Color cs[] = {RED, YELLOW, LIME, SKYBLUE, PINK, WHITE};
    for (int i = 0; i < n; ++i)
        add({{camX + rnd(0, cfg::LOGICAL_W), rnd(-40, 10)}, {rnd(-20, 20), rnd(20, 70)}, 3.0f, 3.0f,
             rnd(2, 4), 25, cs[GetRandomValue(0, 5)], Shape::Square, 0});
}

void Particles::text(Vector2 p, const std::string& s, Color c, int size) {
    texts_.push_back({{p.x, p.y + lift_}, s, c, size, 0.8f});
}

void Particles::banner(const std::string& s, Color c, float time) {
    bannerText_ = s;
    bannerColor_ = c;
    bannerTime_ = bannerTotal_ = time;
}

void Particles::drawWorld() const {
    for (const auto& p : parts_) {
        const Color c = Fade(p.color, std::min(1.0f, p.life / p.maxLife * 1.5f));
        if (p.shape == Shape::Circle) DrawCircleV(p.pos, p.size, c);
        else if (p.shape == Shape::Square) DrawRectangleRec({p.pos.x, p.pos.y, p.size, p.size}, c);
        else {
            DrawRectangleRec({p.pos.x - p.size, p.pos.y - 0.5f, p.size * 2 + 1, 1.5f}, c);
            DrawRectangleRec({p.pos.x - 0.5f, p.pos.y - p.size, 1.5f, p.size * 2 + 1}, c);
        }
    }
    for (const auto& t : texts_) {
        const int size = t.life > 0.68f ? t.size + 10 : t.size; // "pop" inicial
        sprites::text(t.text.c_str(), t.pos.x, t.pos.y, size, t.color);
    }
}

void Particles::drawBanner() const {
    if (bannerTime_ <= 0) return;
    const float age = bannerTotal_ - bannerTime_;
    const float scale = age < 0.15f ? 2.0f - age / 0.15f : 1.0f; // entra grande e encolhe
    const float size = 30.0f * scale;
    const Font f = GetFontDefault();
    const Vector2 m = MeasureTextEx(f, bannerText_.c_str(), size, size / 10);
    const Vector2 at{(cfg::SCREEN_W - m.x) / 2, 96 - m.y / 2};
    DrawTextEx(f, bannerText_.c_str(), {at.x + 2, at.y + 2}, size, size / 10, BLACK);
    DrawTextEx(f, bannerText_.c_str(), at, size, size / 10, bannerColor_);
}
