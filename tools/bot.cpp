#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <set>
#include <string>
#include "Game.h"
// Uso: bot [fase inicial] [pasta das imagens] [so]   ('so' = para ao terminar a fase inicial)
int main(int argc, char** argv){
    const int first = argc > 1 ? std::atoi(argv[1]) : 0;
    const std::string outDir = argc > 2 ? std::string(argv[2]) + "/" : "";
    const bool only = argc > 3;
    SetTraceLogLevel(LOG_WARNING);
    InitWindow(640,360,"t");
    RenderTexture2D rt = LoadRenderTexture(cfg::SCREEN_W,cfg::SCREEN_H);
    Game g; std::set<std::string> shots;
    auto snap=[&](const std::string& n){ if(!shots.insert(n).second) return;
        BeginTextureMode(rt); ClearBackground(BLACK); g.draw(); EndTextureMode();
        Image i=LoadImageFromTexture(rt.texture); ImageFlipVertical(&i); ImageFormat(&i, PIXELFORMAT_UNCOMPRESSED_R8G8B8);
        ExportImage(i,(outDir+"s_"+n+".png").c_str()); UnloadImage(i); };
    g.animate(1.3f); snap("00title");
    MenuInput ok; ok.confirm=true; MenuInput dir; dir.dx=1;
    g.navigate(ok); g.animate(1.7f); snap("01escolha"); g.navigate(ok);
    snap("02mapa"); g.navigate(dir); snap("03mapa_sp"); MenuInput esq; esq.dx=-1; g.navigate(esq); g.navigate(ok);
    if(first>0) g.startStage(first,0,cfg::PLAYER_START_LIVES);
    float t=0, stageStart=0; int stage=first, deaths=0;
    for(long f=0; f<120L*1500; ++f, t+=cfg::FIXED_DT){
        g.animate(cfg::FIXED_DT);
        if(only && (g.stageIndex()!=first || g.screen()==Screen::StageClear)){ printf("FASE %d OK t=%.0f curas=%d danos=%d\n",first,t,deaths,g.hitsTaken()); printf("  fitinhas da moto %d/%d\n",g.ride().ribbons(),g.ride().total()); snap("clear"+std::to_string(first)); break; }
        if(g.screen()==Screen::StageClear){ snap("clear"+std::to_string(stage)); g.menu(true,false,false,false); }
        if(g.screen()==Screen::Map){ printf("MAPA t=%.0f\n",t); snap("zz_mapa"); break; }
        if(g.screen()==Screen::Travel){ static int tr=0; if(++tr%60==0) snap("viagem"+std::to_string(100+tr/60)); static bool told=false; if(!told){ told=true; printf("tour ate a viagem: %.0f s\n",t-stageStart); } static float lane=0; if(g.ride().riding()) lane+=cfg::FIXED_DT; Input ri; ri.up=std::fmod(lane,2.f)<.6f; ri.down=std::fmod(lane,2.f)>1.f&&std::fmod(lane,2.f)<1.6f; g.feedInput(ri); g.step(cfg::FIXED_DT); g.takeSounds(); continue; }
        if(g.screen()==Screen::Victory){ snap("zz_win"); printf("VITORIA t=%.0f score=%d curas=%d\n",t,g.combo().score,deaths); break; }
        if(g.screen()==Screen::GameOver){ printf("gameover fase %d\n",stage); g.menu(true,false,false,false); }
        if(g.stageIndex()!=stage){ stage=g.stageIndex(); stageStart=t; printf("-> fase %d %s t=%.0f\n",stage,g.stage().name,t); fflush(stdout); }
        if(t-stageStart>300){ printf("TRAVOU fase %d arena %d px=%.0f cam=%.0f ball=%d bx=%.0f enemies=%zu\n",stage,g.camera().arena(),g.player().position().x,g.camera().x(),(int)g.ball().state(),g.ball().position().x,g.enemies().size()); for(auto&e:g.enemies()) printf("  e %d %.0f %.0f hp=%d\n",(int)e.type(),e.pos.x,e.pos.y,e.hp); if(g.boss()) printf("  boss hp=%d x=%.0f st=%d\n",g.boss()->hp,g.boss()->pos.x,(int)g.boss()->state()); break; }
        Input in; const Player& p=g.player(); const Ball& b=g.ball();
        float px=p.position().x, tx=1e9, tz=p.z(), danger=1e9; bool bomb=false; static float hold=0;
        for(auto&e:g.enemies()) if(e.alive()){ if(std::fabs(e.pos.x-px)<std::fabs(tx-px)){ tx=e.pos.x; tz=e.z; } if(e.harmful() && std::fabs(e.z-p.z())<16) danger=std::min(danger,std::fabs(e.pos.x-px)); }
        if(g.miniBoss()&&g.miniBoss()->alive()){ tx=g.miniBoss()->pos.x; tz=g.miniBoss()->z; if(g.miniBoss()->harmful()) danger=std::fabs(tx-px); }
        if(g.boss()&&g.boss()->alive()&&!g.arenaClear()&&g.stage().arenas[g.camera().arena()].boss!=BossKind::NENHUM){ tx=g.boss()->pos.x; tz=g.boss()->z; danger=g.boss()->harmful()&&std::fabs(tz-p.z())<16?std::fabs(tx-px):1e9f;
            if(g.keeper()){ bomb=g.keeper()->guarding(); tx=g.keeper()->pos.x; tz=g.keeper()->guarding()?g.keeper()->z:p.z(); }
            for(auto&s:g.boss()->shots()) if(std::fabs(s.pos.x-px)<55 && s.pos.y>170) danger=0;
            if(g.boss()->state()==Boss::State::Jumping) danger=0; }
        if(g.arenaClear()){ if(b.state()==BallState::NO_PE) in.right=true; else in.recall=true; }
        else {
            if(tx<1e8){ if(tx>px+2 && (p.facing()<0 || tx-px>150)) in.right=true; if(tx<px-2 && (p.facing()>0 || px-tx>150)) in.left=true; }
            if(std::fabs(tz-p.z())>5){ if(tz<p.z()) in.up=true; else in.down=true; }
            if(b.state()==BallState::NO_PE && std::fabs(tx-px)<(g.keeper()?330:240)){
                if(bomb){ in.kickHeld=hold<.7f; if(hold==0) in.kick=true; hold+=cfg::FIXED_DT; if(hold>=.7f) hold=0; }
                else { hold=0; if(f%6==0 && std::fabs(tz-p.z())<12) in.kick=true; } }
            if(b.state()!=BallState::NO_PE && f%140==0) in.recall=true;
        }
        if(danger<45 && p.onGround()) in.jump=true;
        if(g.charge()>=1) snap("bomba"+std::to_string(stage));
        if(b.power()) snap("voo_bomba"+std::to_string(stage));
        if(g.keeper() && !g.keeper()->guarding()) snap("goleiro_caido");
        if(stage==0||stage==2){ const int c=static_cast<int>(px/300); if(px-c*300<4) snap("tour"+std::to_string(100+c)); }
        if(stage==0){ static float shot=0; if((shot+=cfg::FIXED_DT)>2.5f){ shot=0; static int n=0; snap("rio"+std::to_string(100+n++)); }
            if(g.patrol().on && std::fabs(g.patrol().x-g.camera().x()-240)<4) snap("ronda_praia");
            if(px>1345 && p.z()<-7) in.up=false; }
        in.jumpHeld=true;
        if(p.lives()<2){ const_cast<Player&>(p).heal(); deaths++; }
        g.feedInput(in); g.step(cfg::FIXED_DT); g.takeSounds();
        if(g.player().celebrating() && g.player().celebrationTime()>1.1f) snap("festa"+std::to_string(stage));
        if(g.boss() && g.boss()->phase2()) snap("boss"+std::to_string(stage));
        if(b.state()==BallState::VOANDO && t-stageStart>4 && !g.enemies().empty()) snap("jogo"+std::to_string(stage));
        const int a=g.camera().arena();
        const std::string key=(stage<10?"0":"")+std::to_string(stage);
        if(t-stageStart>1.0f && t-stageStart<1.1f) snap(key+"a");
        if(a==2 && t-stageStart>3 && g.stage().type==StageType::CITY_TRANSITION) snap(key+"orla");
        if(a==(int)g.stage().arenas.size()-1 && std::fabs(g.camera().x()-g.stage().arenas[a].camX)<1 && f%600==0) snap(key+"z");
    }
    CloseWindow();
}
