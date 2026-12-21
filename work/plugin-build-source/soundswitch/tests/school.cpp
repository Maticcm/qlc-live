#include "../schoolrig.h"
#include "../operatorcue.h"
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
        for(int i=1;i<=512;++i)
            if(!((i>=101&&i<=104)||(i==161||i==163||i==165||i==168||i==193||i==194||i==195||i==198)||(i>=111&&i<=115)||(i>=121&&i<=125)||i==141||i==142||i==144||
                 (i>=225&&i<=228)||i==230||i==232||(i>=257&&i<=260)||i==262||i==264))
                CHECK(!f.at(i-1));
        for(int i:{101,168,198,115,121,141,232,264}) CHECK(uchar(f.at(i-1))<=12);
    }
    src.fill(0); src[120]=src[121]=char(255);
    CHECK(render(src,Patch::parse(R"({"profile":"school-v1","limit":12,"A121-8":true})")).mid(120,8).toHex()=="0cff000000000000");
    src[224]=src[233]=src[234]=src[245]=char(255);
    CHECK(render(src,all).at(229)==16);
    OperatorCue cue;
    OperatorCue::Values values{2,48,0,0,0,64,64};
    std::array<std::uint8_t,512> sample{};
    const auto now=OperatorCue::Clock::now();
    CHECK(!cue.update(false,values,now));
    CHECK(!cue.update(true,{},now));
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
    return 0;
}
