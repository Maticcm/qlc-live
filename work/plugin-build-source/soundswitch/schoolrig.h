#pragma once
#include <QByteArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QFile>
#include <QCoreApplication>
#include <algorithm>
#include <array>

// One-based physical starts. Sources are the existing Live.qxw buses,
// including scenes that bypass the Python mixer. No raw channel pass-through.
namespace SchoolRig {
struct Patch {
    bool par12=false, party=false, left=false, right=false, derby=false;
    int limit=0;
    bool par18=false,outerL=false,outerR=false;
    struct Aim { int pan,tilt,panSpan,tiltSpan; };
    Aim aim[4]={{32,48,18,24},{128,120,18,24},{128,120,18,24},{32,48,18,24}};
    static Patch parse(const QByteArray &json) {
        const auto o=QJsonDocument::fromJson(json).object();
        if (o.value("profile").toString()!="school-v1") return {};
        const int cap=o.value("limit").toInt();
        if (cap<1 || cap>255) return {};
        Patch p{o.value("A121-8").toBool(),o.value("d111-6").toBool(),
                o.value("A225-11").toBool(),o.value("A257-11").toBool(),
                o.value("A141-5").toBool(),cap,o.value("A101-7").toBool(),
                o.value("A161-12").toBool(),o.value("A193-basic").toBool()};
        int i=0;
        for (auto key:{"F1","P4","P7","F9"}) {
            auto a=o.value(key).toObject();
            if (!a.isEmpty()) {
                Aim v{a["pan"].toInt(-1),a["tilt"].toInt(-1),a["panSpan"].toInt(999),a["tiltSpan"].toInt(999)};
                if (v.pan<0 || v.pan>255 || v.tilt<0 || v.tilt>255 ||
                    v.panSpan < -64 || v.panSpan > 64 || v.tiltSpan < -64 || v.tiltSpan > 64) return {};
                p.aim[i]=v;
            }
            ++i;
        }
        return p;
    }
    static Patch load() {
        QFile f(QCoreApplication::applicationDirPath()+"/../Live/physical.json");
        return f.open(QIODevice::ReadOnly) ? parse(f.readAll()) : Patch{};
    }
};
struct Colour { int r,g,b,slot; };
template<size_t N> inline int nearest(int r,int g,int b,const Colour (&palette)[N]) {
    const int peak=std::max({1,r,g,b});
    int best=200000,slot=0;
    for (const auto &c:palette) {
        const int x=r*255/peak-c.r,y=g*255/peak-c.g,z=b*255/peak-c.b;
        const int d=x*x+y*y+z*z;
        if (d<best) { best=d; slot=c.slot; }
    }
    return slot;
}
inline QByteArray render(const QByteArray &data,const Patch &p) {
    QByteArray frame(512,0);
    if (!p.limit || data.size()<284 || std::all_of(data.cbegin(),data.cend(),[](char v){return v==0;})) return frame;
    auto in=[&](int address){return int(uchar(data.at(address-1)));};
    auto put=[&](int address,int v){frame[address-1]=char(v);};
    auto level=[&](int a){return (in(a)*p.limit+127)/255;};
    auto par=[&](int a,int rgb,int master){
        const int r=in(a+1),g=in(a+2),b=in(a+3),w=std::min({r,g,b});
        put(master,level(a)); put(rgb,r-w); put(rgb+1,g-w); put(rgb+2,b-w); put(rgb+3,w);
    };
    if (p.par12) par(121,122,121);
    if (p.party) par(111,111,115);
    if (p.par18) {
        put(101,level(101));
        for (int c=102;c<=104;++c) put(c,in(c));
    }
    auto aim=[&](int a,int index,bool outer){
        const auto &v=p.aim[index];
        auto axis=[&](int source,int center,int span,int origin,int width,int coarse,int fine){
            int delta=std::clamp(in(source)*256+in(source+1)-origin,-width,width);
            int position=std::clamp(center*256+delta*span*256/width,0,65535);
            put(coarse,position>>8);
            if (!outer) put(fine,position&255);
        };
        axis(a+1,v.pan,v.panSpan,21845,5461,a,a+2);
        axis(a+3,v.tilt,v.tiltSpan,10923,10923,outer && index==0?a+2:a+1,a+3);
    };
    auto outer=[&](int a,int index,int colour){
        constexpr Colour colours[]={{255,255,255,0},{255,0,0,16},{0,0,255,32},
            {0,255,0,48},{160,0,255,64}};
        aim(a,index,true);
        put(colour,nearest(255-in(a+8),255-in(a+10),255-in(a+9),colours));
        put(colour+1,in(a+12)==16 ? 16 : 0);
        put(colour+3,in(a+21) ? level(a) : 0);
    };
    if (p.outerL) outer(161,0,165);
    if (p.outerR) outer(193,3,195);
    auto pico=[&](int a){
        constexpr Colour colours[]={{255,255,255,5},{255,0,0,16},{255,110,0,27},
            {255,255,0,38},{0,255,0,49},{0,0,255,60},{0,255,255,71},{160,0,255,82}};
        // Static gobo range only. No shake or rotation.
        aim(a,a==225?1:2,false);
        put(a+5,nearest(255-in(a+8),255-in(a+10),255-in(a+9),colours));
        constexpr int marks[]={0,16,35,54,73,91};
        for (int i=1;i<6;++i)
            if (in(a+12)==marks[i]) put(a+6,i*16);
        put(a+7,in(a+21) ? level(a) : 0);
    };
    if (p.left) pico(225);
    if (p.right) pico(257);
    if (p.derby && in(136)==255 && level(131)) {
        constexpr Colour colours[]={{255,0,0,13},{0,255,0,28},{0,0,255,43},
            {255,255,255,58},{255,255,0,73},{255,0,255,88},{0,255,255,118}};
        put(141,level(131)); put(142,nearest(in(132),in(133),in(134),colours));
        put(144,in(135)==140 || in(135)==200 ? in(135) : 64);
    }
    // Both 0 and 9 are blackout on Superfly XS CH5. On the measured unit
    // idle 0 can lose the first flash. Keep 9 while conventional lights
    // are live. True blackout, invalid profiles and disabled FX stay zero.
    if (p.derby) {
        for (int a:{101,115,121,141,168,198,232,264}) {
            if (frame.at(a-1)) { put(145,9); break; }
        }
    }
    return frame;
}
}
