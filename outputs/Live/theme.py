import os,secrets,shutil
from local_qlc import STATE,APP
from pathlib import Path
P=Path(__file__).resolve().parent
key=secrets.token_urlsafe(24)
root=APP
def theme():
 (STATE/'live-session').write_text(key)
 part='qml/QtQuick/Controls/Basic'
 src=APP/part
 dst=root/'QtQuick/Controls/Basic'
 if not dst.exists():shutil.copytree(src,dst)
 (dst/'qmldir').write_text('\n'.join(l for l in (src/'qmldir').read_text().splitlines() if not l.startswith('prefer '))+'\n')
 q=dst/'ScrollBar.qml'
 q.write_text((src/q.name).read_text().rstrip()[:-1]+'''
    // Live VC page extension
    Component.onCompleted: Qt.callLater(function() {
        var p=control.parent
        
        if(!p || !p.objectName.startsWith("vcPage") || control.orientation!==Qt.Vertical) return
        while(p && p.objectName!=="virtualConsole")p=p.parent
        if(!p)return
        for(var i=0;i<p.children.length;i++) if(p.children[i].objectName==="liveDesk")return
        var l=Qt.createQmlObject('import QtQuick; Loader {objectName:"liveDesk";anchors.fill: parent; z: 120; focus:true}',p)
        l.setSource("'''+(P/'Deck.qml').as_uri()+'''",{token:"'''+key+'''"})
    })
}
''')
 # Use Qt's incremental raster compositor for the VC only. Capture and the wall keep hardware acceleration.
 return dict(os.environ,QLC_LIVE_DESK='1',QT_QUICK_BACKEND='software',QML_IMPORT_PATH=os.pathsep.join(filter(None,[str(P),os.environ.get('QML_IMPORT_PATH')])),QT_FORCE_STDERR_LOGGING='1',QT_LOGGING_RULES='*.debug=false')




