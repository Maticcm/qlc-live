// Read-only, latest-pair preview surface. No GL calls or network on the desk thread.
#include <QtQuick/QQuickItem>
#include <QtQuick/QQuickWindow>
#include <QtQuick/QSGSimpleTextureNode>
#include <QtQml/QQmlExtensionPlugin>
#include <QtCore/QTimer>
#include <QtGui/QImage>
#include <windows.h>
#include <atomic>

class WallMonitor : public QQuickItem {
    Q_OBJECT
    Q_PROPERTY(QString feed READ feed WRITE setFeed NOTIFY feedChanged)
    Q_PROPERTY(bool cue MEMBER cue NOTIFY cueChanged)
    static constexpr int W=480, H=270, N=W*H*4, header=64;
    QString name;
    const unsigned char *view=nullptr;
    unsigned int last=0;
    bool cue=false;
    QTimer timer;
    void detach() {
        if(view) UnmapViewOfFile(view);
        view=nullptr;
        last=0;
    }
    unsigned int serial() const {
        return reinterpret_cast<const std::atomic<unsigned int> *>(view)->load(std::memory_order_acquire);
    }
    void check() {
        if(name.isEmpty() || !isVisible() || !window() || !window()->isExposed()) return;
        if(!view) {
            QString key=QStringLiteral("Local\\QLCWall_")+name;
            HANDLE h=OpenFileMappingW(FILE_MAP_READ,FALSE,reinterpret_cast<LPCWSTR>(key.utf16()));
            if(!h) return;
            view=static_cast<const unsigned char *>(MapViewOfFile(h,FILE_MAP_READ,0,0,header+6*N));
            CloseHandle(h);
        }
        if(view && serial()!=last) update();
    }
public:
    WallMonitor() {
        setFlag(ItemHasContents,true);
        timer.setTimerType(Qt::PreciseTimer);
        timer.setInterval(12);
        connect(&timer,&QTimer::timeout,this,&WallMonitor::check);
        connect(this,&QQuickItem::visibleChanged,this,[this]{
            if(isVisible()) timer.start(); else timer.stop();
        });
        timer.start();
    }
    ~WallMonitor() override {detach();}
    QString feed() const {return name;}
    void setFeed(const QString &s) {
        if(name==s) return;
        detach();name=s;emit feedChanged();update();
    }
signals:
    void feedChanged();
    void cueChanged();
protected:
    QSGNode *updatePaintNode(QSGNode *old,UpdatePaintNodeData *) override {
        auto *node=static_cast<QSGSimpleTextureNode *>(old);
        if(name.isEmpty()){delete node;return nullptr;}
        if(!view) return node;
        const unsigned int seq=serial();
        if(node) node->setRect(boundingRect());
        if(!seq || (node && seq==last)) return node;
        // GL rows are bottom-up. Qt's raster scene graph ignores the node mirror flag.
        // Flip while copying so the texture never references the live slot.
        const auto *pixels=view+header+N*(2*(seq%3)+(cue?1:0));
        QImage img=QImage(pixels,W,H,W*4,QImage::Format_RGBX8888).flipped(Qt::Vertical);
        if(serial()-seq>=2 || img.isNull()) return node;
        auto *texture=window()->createTextureFromImage(img,QQuickWindow::TextureIsOpaque);
        if(!texture) return node;
        if(!node) {
            node=new QSGSimpleTextureNode;
            node->setOwnsTexture(true);
            node->setFiltering(QSGTexture::Linear);
            node->setRect(boundingRect());
        }
        node->setTexture(texture);
        last=seq;
        return node;
    }
};
class WallVideoPlugin : public QQmlExtensionPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QQmlExtensionInterface_iid)
public:
    void registerTypes(const char *uri) override { qmlRegisterType<WallMonitor>(uri,1,0,"WallMonitor"); }
};
#include "monitor.moc"
