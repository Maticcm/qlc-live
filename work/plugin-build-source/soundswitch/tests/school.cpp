#include "../schoolrig.h"
#include "../operatorcue.h"
#include "../manualgate.h"
#include <cstdlib>
#define CHECK(x) do { if (!(x)) return __LINE__; } while (0)
int main() {
    using namespace SchoolRig;
    QByteArray src(512,char(255)), zero(512,0);
    CHECK(render(src,Patch{})==zero);
    CHECK(render(src,Patch::parse("{\"profile\":\"school-v1\",\"limit\":256,\"A121-8\":true}"))==zero);
    Patch all{true,true,true,true,true,12,true,true,true};
    CHECK(render(zero,all)==zero);
    CHECK(render(src.left(260),all)==zero);
    for(int v=0;v<=255;++v) {
        src.fill(char(v));
        auto f=render(src,all);
        CHECK(f.size()==512);
        CHECK(f.at(144)==0 || f.at(144)==9);
        for(int i=1;i<=512;++i)
            if(!((i>=101&&i<=104)||(i==161||i==163||i==165||i==166||i==168||i==193||i==194||i==195||i==196||i==198)||(i>=111&&i<=115)||(i>=121&&i<=125)||i==141||i==142||i==144||i==145||
                 (i>=225&&i<=228)||i==230||i==231||i==232||(i>=257&&i<=260)||i==262||i==263||i==264))
                CHECK(!f.at(i-1));
        for(int i:{101,168,198,115,121,141,232,264}) CHECK(uchar(f.at(i-1))<=12);
    }
    src.fill(0); src[120]=src[121]=char(255);
    CHECK(render(src,Patch::parse(R"({"profile":"school-v1","limit":12,"A121-8":true})")).mid(120,8).toHex()=="0cff000000000000");
    src[224]=src[233]=src[234]=src[245]=char(255);
    CHECK(render(src,all).at(229)==16);
    src[236]=91;
    CHECK(render(src,all).at(230)==80);
    src[236]=char(255);
    CHECK(render(src,all).at(230)==0);
    CHECK(render(src,all).at(144)==9);
    auto noFx=all;
    noFx.derby=false;
    CHECK(render(src,noFx).at(144)==0);
    OperatorCue cue;
    OperatorCue::Values values{2,48,0,0,0,64,64};
    std::array<std::uint8_t,512> sample{};
    const auto now=OperatorCue::Clock::now();
    CHECK(!cue.update(false,values,now));
    CHECK(!cue.update(true,{},now));
    CHECK(cue.update(true,values,now));
    cue.apply(sample,now);
    CHECK(!sample[300] && !cue.active);
    sample[167]=1;
    CHECK(cue.update(true,values,now));
    cue.apply(sample,now);
    CHECK(sample[300]==192 && sample[302]==8 && sample[308]==64);
    sample.fill(0);
    cue.apply(sample,now+std::chrono::milliseconds(181));
    CHECK(sample[300]==0);
    CHECK(!cue.update(false,values,now+std::chrono::milliseconds(200)));
    CHECK(cue.update(true,values,now));
    for(int i=1;i<20;++i) CHECK(cue.update(false,values,now+std::chrono::milliseconds(100*i)));
    CHECK(!cue.update(false,values,now+std::chrono::seconds(2)));
    cue.clear();
    CHECK(!cue.valid(now));
    ManualGate gate;
    gate.whiteBank=true;
    for (double hz:{1.,1.5,2.,2.5,2.6,6.,12.,15.,20.}) {
        for (int depth:{0,25,50,75,100}) {
            gate.clear();
            for (int tick=0;tick<100;++tick) {
                auto t=now+std::chrono::milliseconds(tick*25);
                if (tick%4==0) gate.update(255,hz,depth,t);
                sample.fill(0);
                for (int a:{168,232,264,198,121,101,115,141}) sample[a-1]=200;
                gate.apply(sample,t);
                const int period=int(std::lround(40./hz));
                const int expected=tick%period<period/2?200:200-2*depth;
                for (int a:{168,198,121,101,115,141}) CHECK(sample[a-1]==expected);
                for (int a:{232,264}) {
                    const int phase=(tick+(period>=8?1:0))%period;
                    const int pico=phase<period/2?200:200-2*depth;
                    CHECK(sample[a-1]==pico);
                    CHECK(sample[a]==(pico==0?10:0));
                }
                CHECK(sample[144]==(depth ? ((tick+1)%period<period/2?189:9) : 0));
                CHECK(sample[142]==0 && sample[300]==0);
            }
        }
    }
    for (int lead: {-1,0,1,2}) {
        for (int rate=60;rate<=200;++rate) {
            ManualGate fx;
            fx.whiteBank=true;
            fx.fastLead=lead;
            fx.update(1,rate/10.,100,now);
            for (int tick=0;tick<fx.period*3;++tick) {
                auto t=now+std::chrono::milliseconds(tick*25);
                if (tick%4==0) fx.update(1,rate/10.,100,t);
                sample.fill(0);
                sample[167]=sample[140]=200;
                sample[143]=140;
                sample[144]=9;
                fx.apply(sample,t);
                CHECK(sample[140]==(lead<0?0:sample[167]));
                CHECK(sample[144]==(lead>=0 && (tick+lead)%fx.period<fx.period/2?189:9));
                CHECK(sample[143]==140 && sample[142]==0 && sample[300]==0);
            }
            fx.clear();
            sample[140]=200;sample[144]=9;
            fx.apply(sample,now);
            CHECK(sample[140]==200 && sample[144]==9);
        }
    }
    gate.clear();
    gate.update(1,1,100,now);
    sample.fill(0);
    gate.apply(sample,now);
    CHECK(sample[144]==0); // Blackout cannot be relit by the gate.
    sample[160]=42;
    sample[231]=200;
    gate.apply(sample,now);
    CHECK(!sample[144]);
    sample[167]=100;
    gate.apply(sample,now);
    CHECK(sample[144]==189 && sample[140]==0);
    gate.whiteBank=false;
    sample.fill(0);
    sample[167]=100;
    gate.apply(sample,now);
    CHECK(sample[144]==0);
    gate.whiteBank=true;
    sample[140]=200;
    gate.apply(sample,now+std::chrono::milliseconds(351));
    CHECK(sample[144]==0);
    gate.update(6,15,100,now);
    sample.fill(0);
    gate.apply(sample,now);
    CHECK(sample[232]==0 && sample[264]==0);
    sample[231]=200;
    gate.apply(sample,now+std::chrono::milliseconds(351));
    CHECK(!sample[232] && !gate.mask);
    return 0;
}
