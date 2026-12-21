#include "../schoolrig.h"
#include <QXmlStreamReader>
#include <QHash>
#include <iostream>

// Read logical QLC sequence steps directly. No device or network APIs.
int main(int argc, char **argv) {
    if (argc!=3) return 1;
    QFile profile(argv[1]),workspace(argv[2]);
    if (!profile.open(QIODevice::ReadOnly)||!workspace.open(QIODevice::ReadOnly)) return 2;
    const auto patch=SchoolRig::Patch::parse(profile.readAll());
    if (!patch.limit) return 3;
    QXmlStreamReader xml(&workspace);
    QHash<int,int> starts{{101,161},{102,193},{103,225},{104,257},
                          {201,101},{202,111},{203,121},{204,131}};
    QByteArray logical(512,0);
    int steps=0,shows=0;
    bool sequence=false;
    int hits[7]={};
    while (!xml.atEnd()) {
        xml.readNext();
        if (xml.isEndElement() && xml.name()==QStringLiteral("Function")) sequence=false;
        if (!xml.isStartElement()) continue;
        if (xml.name()==QStringLiteral("Function")) {
            const auto type=xml.attributes().value("Type");
            sequence=type==QStringLiteral("Sequence");
            if (sequence) logical.fill(0);
            if (type==QStringLiteral("Show")) ++shows;
        }
        if (!sequence || xml.name()!=QStringLiteral("Step")) continue;
        const auto entries=xml.readElementText().split(':');
        if (entries.size()%2) return 4;
        for (int j=0;j<entries.size();j+=2) {
            int id=entries[j].toInt();
            if (!starts.contains(id)) return 5;
            const auto pairs=entries[j+1].split(',');
            if (pairs.size()%2) return 6;
            for (int k=0;k<pairs.size();k+=2) {
                int offset=pairs[k].toInt();
                if (offset<0 || offset>=(id<200?28:10)) return 7;
                logical[starts[id]-1+offset]=char(pairs[k+1].toInt());
            }
        }
        const auto out=SchoolRig::render(logical,patch);
        if (out.size()!=512 || out.mid(300)!=QByteArray(212,0)) return 8;
        for (int a:{105,106,107,116,126,127,128,141,142,143,144,167,197,233,234,235,265,266,267})
            if (out.at(a-1)) return 9;
        if (out.at(144)!=0 && out.at(144)!=9) return 13;
        int n=0;
        for(int a:{101,115,121,168,198,232,264}) {
            if (uchar(out.at(a-1))>patch.limit) return 10;
            hits[n++]+=out.at(a-1)!=0;
        }
        ++steps;
    }
    if (xml.hasError() || shows!=2 || !steps) return 11;
    for(int count:hits) if(!count) return 12;
    std::cout << shows << " shows, " << steps << " frames. All seven continuous lanes present, effect and laser dark.\n";
}
