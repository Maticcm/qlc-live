import QtQuick
Rectangle {
 id: deck
 property string token
 property bool outputMenu:false
 OutputRoute {
  id:route
  manager:typeof ioManager!=="undefined"?ioManager:null
  online:deck.online
  onStatusChanged:{
   if(online&&usb&&(status==="Fault"||status==="Disconnected")){
    operatorPanel.disarm()
    cmd("stop",0)
   }
   if(online)cmd("usbStatus",status)
  }
  onActiveChanged:if(online&&active!==s.outputRoute)cmd("outputRoute",active)
 }

 QtObject {
  id:s
  property var page
  property var pageSeq
  property var displayPage
  property var audioEnabled
  property var audioBpm
  property var audioDevice
  property var audioState
  property var qlcBpm
  property var follow
  property var wallReady
  property var wallLinked
  property var wallLoop
  property var wallScene
  property var wallNext
  property var loopNames
  property var loopBars
  property var laserMode
  property var laserCue
  property var laserRays
  property var laserSource
  property var laserLevel
  property var laserNames
  property var laserReverse
  property var laserWidth
  property var laserSpeed
  property var laserOn
  property var laserPattern
  property var lookInks
  property var inks
  property var motifs
  property var whitePulse
  property var rigMaster
  property var rigRGB
  property var outputRGB
  property var loopClock
  property var activeMotion
  property var activeAim
  property var loops
  property var queued
  property var loopRate
  property var loopEnergy
  property var loopSize
  property var loopPhase
  property var loopReverse
  property var loopAim
  property var loopPaint
  property var loopColors
  property var loopMode
  property var loopQuant
  property var loopFade
  property var loopRelease
  property var loopBank
  property var resume
  property var direct
  property var derby
  property var derbyIndex
  property var wookieDefault
  property var wookieSave
  property var fxStrobe
  property var fxLead
  property var usbStatus
  property var preferMicro
  property var outputRoute
  property var preview
  property var held
  property var midi
  property var bank
  property var black
  property var bpm
  property var centers
  property var colors
  property var count
  property var darkMove
  property var division
  property var frozen
  property var gm
  property var hit
  property var hz
  property var interval
  property var labels
  property var lanes
  property var show
  property var patchReady
  property var mediaErrors
  property var showMs
  property var loopProgress
  property var live
  property var look
  property var mask
  property var meters
  property var mute
  property var names
  property var play
  property var positions
  property var previous
  property var pulse
  property var pulseDepth
  property var pulseGlow
  property var pulsePhase
  property var rate
  property var recall
  property var locked
  property var riseMs
  property var saved
  property var side
  property var slot
  property var slots
  property var solo
  property var stored
  property var strobeDepth
  property var gateMask
  property var strobing
  property var taps
  property var trim
 }
 // The embedded QLC+ toolbar uses integer BPM. Mirror the live clock there.
 function emergencyStop(){
  if(typeof qlcplus!=="undefined")qlcplus.stopAllFunctions()
  if(typeof simpleDesk!=="undefined")simpleDesk.resetUniverse(0)
 }
 property int lastNative:-1
 function readTempo(){
  if(!online||typeof ioManager==="undefined")return
  if(s.audioEnabled && s.audioState==="tracking" && !s.show && ioManager.beatType==="INTERNAL"){
   let detected=Math.round(s.audioBpm)
   if(detected>=50 && detected<=220 && ioManager.bpmNumber!==detected)ioManager.bpmNumber=detected
  }
  let nativeRate=ioManager.bpmNumber
  if(nativeRate>=50&&nativeRate<=220&&lastNative!==nativeRate){
   lastNative=nativeRate
   cmd("qlcBpm",nativeRate)
  }
 }
 Connections {
  target:typeof ioManager!=="undefined"?ioManager:null
  function onBpmNumberChanged(){readTempo()}
 }
 Timer{interval:400;repeat:true;running:online;onTriggered:readTempo()}
 property int revision:0
 property int dragging:0
 property int submitted:0
 property int acknowledged:0
 // Pointer events have their own latest-value path. Sequence numbers reject late arrivals.
 property double streamId:Date.now()
 property int serial:0
 property double nextDrag:0
 property var pendingDrag:null
 property int dragMask:0
 property string dragSide:""
 property int outstanding:0
 property bool needsRead:false
 Timer{id:dragFlush;interval:12;repeat:false;onTriggered:flushDrag()}
 function flushDrag(){
  dragFlush.stop()
  if(!pendingDrag||outstanding>=2)return
  let packet=pendingDrag
  pendingDrag=null
  outstanding++
  nextDrag=Date.now()+12
  let req=new XMLHttpRequest()
  req.open("POST","http://127.0.0.1:18495/"+token)
  req.onreadystatechange=function(){
   if(req.readyState!==4)return
   outstanding--
   if(req.status===200)last=Date.now()
   if(pendingDrag)flushDrag()
   if(!dragging&&!outstanding){needsRead=true;pump()}
  }
  req.send(JSON.stringify(packet))
 }
 function beginDrag(){if(!dragging){dragMask=s.mask;dragSide=s.side}dragging++}
 function endDrag(){dragging=Math.max(0,dragging-1);flushDrag();if(!outstanding)pump()}
 property var queue: []
 property bool busy:false
 property var inflight:null
 property double last:Date.now()
 property bool online:false
 property bool gateSent:false
 property bool startupRouteChecked:false
 Timer{
  interval:750
  running:deck.online&&!deck.startupRouteChecked&&s.preferMicro!==undefined
  onTriggered:{
   deck.startupRouteChecked=true
   route.scan()
   cmd("usbStatus",route.status)
   if(s.patchReady && s.preferMicro && s.black && !s.live && !s.show && route.available("Micro"))
    route.selectOutput("Micro")
  }
 }
 property bool fallback:false
 property bool storeMode:false
 property int tab:0
 property bool visuals:false
 property int screen:0
 function navigate(n,local){outputMenu=false;laserEditor=false;
  visuals=n===10
  if(visuals)return
  if(screen!==n){
   screen=n
   writePos=false;writeCue=false;storeMode=false
  }
  tab=[0,2,0,0,0,0,5,1,5,6][n]
  if(local&&(s.page!==n||busy))cmd("page",n)
 }
 readonly property bool canAccent:online&&!!s.live&&!s.show&&!s.black
 property bool writePos:false
 property bool writeCue:false
 readonly property int firstSpot:s.lanes?Math.max(0,s.lanes.slice(0,4).findIndex((l,i)=>s.mask&(1<<i))):0
 readonly property color mint:"#63d5b6"
 readonly property color gold:"#edb75c"
 readonly property color rose:"#ff7786"
 readonly property color lilac:"#8fc5e4"
 readonly property color dim:"#adb2ba"
 readonly property color ink:"#101214"
 readonly property var moves:["Still","Sweep","Split","Orbit","Eight","Wave","Ripple","Bloom","Scissor","Lift","Parallel","Cascade","Ellipse"]
 readonly property var beats:["Off","L / R","In / out","Chase","Back","Skip","Pulse","Bounce","Pairs","Roll"]
 readonly property var rates:["¼×","½×","1×","2×","4×","8×"]
 readonly property bool pinned:!!s.loopAim && s.loopAim.some((v,i)=>(s.mask&(1<<i)) && Object.keys(v).length>0)
 readonly property bool paintLoop:screen===9 || (!!s.loops && s.loops.some((v,i)=>(s.mask&(1<<i)) && (v>=0 || (s.queued && s.queued[i]>=0))))
 readonly property var sel:s.lanes?s.lanes.filter((v,i)=>s.mask&(1<<i)):[]
 readonly property var heads:s.lanes?s.lanes.slice(0,4).filter((v,i)=>s.mask&(1<<i)):[]
 function val(k,def=0){
  let a=["motion","aim","mrate","travel","zoom","edge","gobo","slew","spread","easing","transition","order","mirror","reverse","phase"].includes(k)?heads:sel
  return a.length&&a[0][k]!==undefined?a[0][k]:def
 }
 function rateLabel(k){
  let n=val(k)
  return same(k,n)?(n?rates[n-1]:"Linked"):"Mixed rate"
 }
 function same(k,x){
  let a=["motion","aim","mrate","travel","zoom","edge","gobo","slew","spread","easing","transition","order","mirror","reverse","phase"].includes(k)?heads:sel
  if(k==="aim"&&a.some(l=>l.xy))return false
  return a.length && a.every(v=>v[k]===x)
 }
 function cmd(k,x=0){
  if(!online)return
  if(k==="stop"||k==="black"){
   pendingDrag=null;queue=queue.filter(a=>a[0]==="stop"||a[0]==="black"||a[0]==="loopUp"||a[0]==="strobeOff")
   storeMode=false;writePos=false;writeCue=false
  }
  submitted++
  if(dragging&&["laserLevel","laserWidth","loopEnergy","loopSize","loopPhase","loopFade","loopRelease","xy","rgb","level","strip","trim","play","phase","depth","travel","zoom","edge","spread","slew","fade","attack","release","pulseDepth","riseMs","gm","strobeRate","strobeDepth","hit","transition","beatPhase"].includes(k)){
   pendingDrag={stream:streamId,seq:++serial,mask:dragMask,side:dragSide,actions:[[k,x]]}
   if(Date.now()>=nextDrag)flushDrag()
   else if(!dragFlush.running)dragFlush.start()
   return
  }
  queue.push([k,x])
  pump()
 }
 function strike(name){
  cmd(name,Date.now())
 }
 function pump(){
  if(busy)return
  busy=true
  let batch=dragging||outstanding?acknowledged:submitted
  needsRead=false
  let req=new XMLHttpRequest()
  req.open("POST","http://127.0.0.1:18495/"+token)
  req.onreadystatechange=function(){
   if(req.readyState!==4||inflight!==req)return
   busy=false;inflight=null
   if(req.status===200){
    let update=JSON.parse(req.responseText)
    for(let k in update.fields)s[k]=update.fields[k]
    if((update.fields.page!==undefined&&screen!==s.page||visuals&&revision!==0&&update.fields.pageSeq!==undefined)&&!queue.some(a=>a[0]==="page"))navigate(s.page,false)
    fallback=false
    acknowledged=batch;revision=update.rev;last=Date.now();online=true
    const gate=!!(route.usb && route.status==="Streaming" && s.live && !s.black && !s.show && s.strobing && s.rigMaster && s.gateMask)
    if((gate||gateSent) && route.hardware && route.hardware.manualGate){
     if(route.hardware.manualGateFx)
      route.hardware.manualGateFx(gate?s.gateMask:0,s.hz||1,s.strobeDepth||0,s.fxStrobe===false?-1:(s.fxLead===undefined?1:s.fxLead))
     else route.hardware.manualGate(gate?s.gateMask:0,s.hz||1,s.strobeDepth||0)
    }
    gateSent=gate
   }else revision=0
   if(queue.length||needsRead)pump()
  }
  inflight=req
  req.send(JSON.stringify({rev:revision,displayPage:visuals?10:screen,actions:queue.splice(0),light:dragging>0}))
 }
 Timer {interval:50;running:true;repeat:true;onTriggered:{
  if(Date.now()-last>1200){
   if(online)emergencyStop()
   online=false;revision=0;queue=[];pendingDrag=null
   if(inflight&&Date.now()-last>2500){inflight.abort();busy=false;inflight=null;last=Date.now()}
  }
  pump()
 }}
 visible:!fallback
 color:ink
 MouseArea{anchors.fill:parent}
 component Txt: Text{
  color:paper;font.family:"Segoe UI";font.pixelSize:16;font.weight:Font.DemiBold
  verticalAlignment:Text.AlignVCenter
 }
 component Cap: Txt{font.pixelSize:13;font.letterSpacing:.85;color:dim;font.bold:true}
 
 component Btn: Rectangle {
  id:btn
  property string label:""
  property string glyph:""
  property bool on:false
  property color accent:mint
  property color base:keyBg
  property color fg:"#e6e8eb"
  property int fs:16
  property bool hold:false
  property bool smart:false
  property double began:0
  property bool tempoKey:false
  property bool pulseKey:false
  property bool newRoll:false
  Timer{id:tempoHold;interval:600;onTriggered:if(btn.pressed&&online)cmd("tempoHold",btn.newRoll?1:0)}
  signal go()
  signal up()
  width:90;height:44;radius:2
  opacity:enabled?1:.44
  border.width:activeFocus?2:0;border.color:paper
  activeFocusOnTab:visible&&enabled&&!hold
  Keys.onSpacePressed:event=>{if(!hold&&!event.isAutoRepeat)go()}
  Keys.onReturnPressed:event=>{if(!hold&&!event.isAutoRepeat)go()}
  color:ma.pressed?Qt.darker(accent,1.08):on?accent:ma.containsMouse?Qt.lighter(base,1.34):base
  Accessible.role:Accessible.Button
  Accessible.name:label
  property bool pressed:ma.pressed
  property bool heldDown:false
  function releaseHold(cancelled){
   tempoHold.stop()
   if(!heldDown)return
   heldDown=false
   if(cancelled&&smart)cmd("smartGate",["ui",-1])
   else up()
  }
  onVisibleChanged:if(!visible)releaseHold(true)
  onEnabledChanged:if(!enabled)releaseHold(true)
  Glyph{visible:!!btn.glyph;name:btn.glyph;anchors.horizontalCenter:parent.horizontalCenter;y:btn.height*.19;width:27;opacity:btn.on||ma.pressed? 0.62:.87}
  Txt{anchors.fill:parent;anchors.topMargin:btn.glyph?btn.height*.4:0;horizontalAlignment:Text.AlignHCenter;text:btn.label;color:btn.on||ma.pressed?ink:btn.fg;font.pixelSize:btn.fs;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12}
  MouseArea{id:ma;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor
   onPressed:{btn.heldDown=btn.hold;if(btn.tempoKey){btn.newRoll=btn.pulseKey&&!s.pulse;tempoHold.restart()}btn.go()}
   onReleased:btn.releaseHold(false)
   onCanceled:btn.releaseHold(true)
  }
 }
 component Rail: Item{
  id:r
  property string label
  property real value:0
  property int limit:100
  property int zero:0
  property int minimum:0
  property real target:0
  property int sent:-1
  property int releaseId:0
  readonly property real display:handle.pressed || (online && releaseId>acknowledged) ? target : value
  property color tone:mint
  property string suffix:"%"
  signal edit(int xval)
  height:47;width:200
  opacity:enabled?1:.4
  Accessible.role:Accessible.Slider
  Accessible.name:label
  activeFocusOnTab:visible&&enabled
  function step(delta){
   target=Math.min(limit,Math.max(minimum,Math.round(display)+delta))
   edit(target);releaseId=submitted
  }
  Keys.onLeftPressed:step(-1)
  Keys.onRightPressed:step(1)
  Rectangle{anchors.fill:parent;visible:r.activeFocus;color:"transparent";border.color:dim}
  Txt{text:r.label;width:parent.width-51;height:20;font.pixelSize:15;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12;elide:Text.ElideRight}
  Txt{anchors.right:parent.right;text:r.label.includes("mixed")&&!handle.pressed?"—":Math.round(r.display-r.zero)+r.suffix;color:r.tone;font.pixelSize:16;font.family:"Consolas"}
  Rectangle{y:32;width:r.width;height:4;radius:0;color:"#101214"
   Rectangle{width:parent.width*Math.min(1,Math.max(0,(r.display-r.minimum)/(r.limit-r.minimum)));height:4;radius:0;color:r.tone
    Rectangle{x:parent.width-5;y:-6;width:10;height:16;radius:1;color:handle.pressed?r.tone:"#f6f9ff"}
   }
  }
  MouseArea{id:handle;anchors.fill:parent;cursorShape:Qt.PointingHandCursor;preventStealing:true
   function dragTo(v){
    r.target=r.minimum+Math.min(1,Math.max(0,v/width))*(r.limit-r.minimum)
    let next=Math.round(r.target)
    if(r.sent===next)return
    r.sent=next;r.edit(next)
   }
   function finish(){r.releaseId=submitted;endDrag()}
   onWheel:w=>{r.step(Math.sign(w.angleDelta.y));w.accepted=true}
   onPressed:m=>{beginDrag();r.sent=-1;dragTo(m.x)}
   onPositionChanged:m=>{if(pressed)dragTo(m.x)}
   onReleased:m=>{dragTo(m.x);finish()}
   onCanceled:finish()
  }
 }
 component Choices:Row{
  id:choices
  property var items:[]
  property string field
  property color tone:mint
  property int span:400
  property int tall:40
  spacing:6
  Repeater{model:choices.items
   Btn{width:(choices.span+6)/choices.items.length-6;height:choices.tall;label:modelData;accent:choices.tone
    on:choices.field==="loopQuant"?s.loopQuant===index:same(choices.field,index);onGo:cmd(choices.field,index);fs:15}
  }
 }
 property bool laserEditor:false
 readonly property bool laserReady:!route.usb&&online&&!!s.preview&&!!s.live&&!s.show&&!s.black&&s.gm>0
 readonly property string laserStatus:route.usb?(operatorPanel.sending?"DMX cue":operatorPanel.armed?"Armed":"Disarmed"):!s.preview?"Preview unavailable":s.show?"Timecode":s.black?"Blackout":!s.live?"Go live first":!s.gm?"Master at zero":s.laserMode===0?"Off":s.laserLevel===0?"Level at zero":s.laserMode===1&&s.laserSource<0?"Waiting":!s.laserOn?"Rest":s.laserNames&&s.laserCue>=0?s.laserNames[s.laserCue]:"Ready"
 readonly property var pageNames:["Live","Fixtures","Colors","Positions","Movement","Rhythm","Shows","Tempo","Presets","AutoLoops","Visuals"]
 readonly property var pageIcons:["layout-dashboard","sliders-vertical","palette","crosshair","orbit","audio-lines","clapperboard","gauge","layers","infinity","scan-line"]
 readonly property var lookNames:["Atmosphere","Vocal","Breakdown","Build","Drop","Peak","Cinema","Techno","House","Festival","Minimal","Outro"]
 readonly property var lookIcons:["cloud","mic-vocal","eclipse","trending-up","arrow-down-to-line","mountain","film","boxes","house","sparkles","minus","sunset"]
 readonly property var banks:["Fixtures","Parameters","Color","Playback","Motion","Rhythm","AutoLoops","Wall"]
 readonly property var forms:["Straight","Fan","Tight","Cross","Focus","High","Left","Right","Offset","Double X","Parallel"]
 readonly property color surface:"#232528"
 readonly property color field:"#17191c"
 readonly property color rule:"#3b3e42"
 readonly property color keyBg:"#34373b"
 readonly property color paper:"#ebedef"
 readonly property string mono:"Consolas"
 // Lens centers from the audience view. Keep controller lane numbers stable.
 readonly property bool canDerby:route.usb && online && !!s.live && !s.black && !s.show && route.status==="Streaming" && !route.pending
 readonly property bool whitePulse:!!(route.usb && s.whitePulse && online && route.status==="Streaming")
 readonly property var rigOrder:[0,4,5,1,7,-1,2,6,3]
 readonly property var rigX:[26,65,108,151,207,267,344,415,485]
 readonly property var rigNames:["F1","PAR2","PAR3","P4","FX5","LAS6","P7","PAR8","F9"]
 function rigColor(i){
  if(i<0)return "#d85b68"
  return s.rigRGB && route.usb?"#"+s.rigRGB[i]:hue(i)
 }
 function lamp(i){return ["F1","P4","P7","F9","12x3","18x1","PAR8","FX5"][i]}
 function hue(i){return route.usb&&s.rigRGB?"#"+s.rigRGB[i]:s.outputRGB?"#"+s.outputRGB[i]:s.lanes?"#"+s.lanes[i].a:"#999999"}
 function running(i){return !!s.loops&&s.loops[i]>=0}
 function unique(a){return a.filter((v,i)=>a.indexOf(v)===i)}
 function describe(a){return a.length?unique(a).join("  /  "):"—"}
 function loopString(a){return a&&s.loopNames?describe(a.filter(n=>n>=0).map(n=>s.loopNames[n])):"—"}
 readonly property bool underLoop:!!s.loops&&s.loops.some((v,i)=>v>=0&&(i<4||screen===5)&&(s.mask&(1<<i)))
 readonly property bool looping:!!s.loops&&s.loops.some(x=>x>=0)
 readonly property bool queuedAny:!!s.queued&&s.queued.some(x=>x>=0)
 readonly property string song:s.show===61?"Faded":s.show===161?"Save The World":""
 readonly property string pulseTime:s.pulse?["4 beats","2 beats","1 beat","½ beat","¼ beat","⅛ beat"][s.division+2]:"Off"
 component Glyph: Image{
  property string name:""
  source:name?"Glyphs/"+name+".png":""
  width:19;height:width;opacity:.88;mipmap:true;asynchronous:false
 }
 component Line: Rectangle{height:1;color:rule}
 component Num:Txt{font.family:mono;font.weight:Font.Normal;font.pixelSize:16}
 component Bar:Rectangle{
  property string title
  property string detail:""
  width:parent.width;height:43;color:"#2b2d31"
  Txt{x:16;anchors.verticalCenter:parent.verticalCenter;text:parent.title;font.pixelSize:16}
  Num{anchors.right:parent.right;anchors.rightMargin:16;anchors.verticalCenter:parent.verticalCenter;width:parent.width-142;horizontalAlignment:Text.AlignRight;elide:Text.ElideRight;text:parent.detail;color:dim;font.pixelSize:14}
 }
 component Meter:Rectangle{
  id:meter;property real level:0;property color tone:mint
  height:8;color:"#0c0e0f";clip:true
  Rectangle{width:meter.width*Math.max(0,Math.min(meter.level,100))/100;height:meter.height;color:meter.tone}
  Repeater{model:19;Rectangle{x:(index+1)*meter.width/20;width:1;height:meter.height;color:"#222429"}}
 }
 component Fader:Item{
  id:f;property int value:0;property real level:0;property bool main:false
  property int temp:0;property int releaseId:0;property int originValue:0
  readonly property int shown:slide.pressed||releaseId>acknowledged?temp:value
  signal edit(int xval)
  function step(delta){
   temp=Math.min(100,Math.max(0,shown+delta))
   edit(temp);releaseId=submitted
  }
  Accessible.role:Accessible.Slider
  Accessible.name:main?"Grand master":"Fixture level"
  activeFocusOnTab:visible&&enabled
  Keys.onUpPressed:step(1)
  Keys.onDownPressed:step(-1)
  Rectangle{anchors.fill:parent;visible:f.activeFocus;color:"transparent";border.color:dim}
  width:96;height:318
  Num{anchors.horizontalCenter:parent.horizontalCenter;text:f.shown+"%";color:f.main?mint:paper;font.pixelSize:f.main?25:18}
  Item{x:0;y:52;width:f.width;height:f.height-73
   Rectangle{x:parent.width*.42-3;width:6;height:parent.height;color:"#0c0d0e";radius:2}
   Repeater{model:21
    Item{y:(20-index)*parent.height/20;width:parent.width
     Rectangle{anchors.right:parent.right;anchors.rightMargin:parent.width*.58+9;width:index%2?5:10;height:1;color:index%2?"#616469":"#9ea3ab"}
     Num{x:parent.width*.42-39;y:-7;font.pixelSize:11;text:index%4===0?index*5:"";color:dim}
    }
   }
   Rectangle{x:parent.width*.72;y:0;width:10;height:parent.height;color:"#101114"
    Rectangle{anchors.bottom:parent.bottom;width:parent.width;height:Math.max(0,Math.min(1,f.level/100))*parent.height;color:mint}
    Repeater{model:50;Rectangle{y:index*parent.height/50;height:1;width:parent.width;color:"#1a1b1d"}}
   }
   Rectangle{x:parent.width*.42-17;y:parent.height*(1-f.shown/100)-19;width:34;height:38;radius:2;color:"#0d0e10"
    Rectangle{x:1;y:1;width:32;height:35;radius:2;color:slide.pressed?mint:"#b8bdc2"
     Repeater{model:5;Rectangle{x:3;y:[3,7,17,27,31][index];width:26;height:index===2?3:1;color:index===2?"#16181a":"#80858b"}}
    }
   }
   MouseArea{id:slide;anchors.fill:parent;anchors.topMargin:-20;anchors.bottomMargin:-20;preventStealing:true;cursorShape:Qt.SizeVerCursor
    property real offset:0
    function move(y){let n=Math.max(0,Math.min(100,Math.round((1-(y-20-offset)/(height-40))*100)));if(n!==f.temp){f.temp=n;f.edit(n)}}
    onPressed:m=>{beginDrag();f.temp=f.releaseId>acknowledged?f.temp:f.value;offset=m.y-20-(1-f.temp/100)*(height-40);if(Math.abs(offset)>21)offset=0;move(m.y)}
    onPositionChanged:m=>{if(pressed)move(m.y)}
    onReleased:m=>{move(m.y);f.releaseId=submitted;endDrag()}
    onCanceled:endDrag()
    onWheel:w=>{f.step(Math.sign(w.angleDelta.y));w.accepted=true}
   }
  }
 }
 component Dial:Item{
  id:d;property string title;property string param;property real low:0;property real high:100;property string suffix:"%"
  property real raw:Number(s[param]||0);property color tone:mint
  property real local:0;property int releaseId:0
  readonly property real current:turn.pressed||releaseId>acknowledged?local:raw
  function step(delta){turn.change(current+delta*(param==="strobeRate"?0.1:1))}
  Accessible.role:Accessible.Dial
  Accessible.name:title
  activeFocusOnTab:visible&&enabled
  Keys.onLeftPressed:step(-1)
  Keys.onRightPressed:step(1)
  Rectangle{anchors.fill:parent;visible:d.activeFocus;color:"transparent";border.color:dim}
  width:112;height:97
  Cap{anchors.horizontalCenter:parent.horizontalCenter;text:d.title;font.letterSpacing:.45;font.pixelSize:12}
  Item{anchors.horizontalCenter:parent.horizontalCenter;y:22;width:54;height:54
   Repeater{model:27
    Item{x:27;y:27;rotation:-135+index*270/26
     Rectangle{x:-1;y:-27;width:2;height:5;color:index/26<=(d.current-d.low)/(d.high-d.low)?d.tone:"#53565a"}
    }}
   Rectangle{x:7;y:7;width:40;height:40;radius:20;color:"#101214";border.color:turn.containsMouse?d.tone:"#484b50";rotation:-135+270*(d.current-d.low)/(d.high-d.low)
    Rectangle{x:3;y:3;width:34;height:34;radius:17;color:"#393c40"}
    Rectangle{x:19;y:3;width:2;height:13;color:paper}
   }
  }
  Num{y:77;anchors.horizontalCenter:parent.horizontalCenter;color:paper;text:(d.title==="STROBE Hz"?(route.usb?40/Math.round(40/Math.max(1,d.current)):d.current).toFixed(1):Math.round(d.current))+d.suffix}
  MouseArea{id:turn;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.SizeVerCursor;preventStealing:true
   property real origin;property real start
   function change(v){let next=Math.max(d.low,Math.min(d.high,d.title==="STROBE Hz"?Math.round(v*10)/10:Math.round(v)));d.local=next;cmd(d.param,next);d.releaseId=submitted}
   onPressed:m=>{start=d.releaseId>acknowledged?d.local:d.raw;d.local=start;origin=m.y-m.x;beginDrag()}
   onPositionChanged:m=>{if(pressed)change(start+(origin-m.y+m.x)*(d.title==="STROBE Hz"? 0.10:.5))}
   onReleased:endDrag()
   onCanceled:endDrag()
   onWheel:w=>{d.step(Math.sign(w.angleDelta.y));w.accepted=true}
  }
 }
 component Pad:Btn{
  id:padKey
  property int number
  property bool isLoop:false
  property bool pending:isLoop&&!!s.queued&&s.queued.includes(number)
  property string handle:"ui"+(isLoop?"loop":"look")+number
  property bool moment:false
  property string heldKey:""
  width:129;height:62
  enabled:sel.length>0&&!s.show&&(!isLoop||!!s.live)
  on:isLoop?!!s.loops&&s.loops.includes(number):s.look===number
  hold:isLoop
  Accessible.name:caption.text
  onGo:{if(isLoop){heldKey=handle;moment=true;cmd("loop",[number,heldKey])}else cmd("look",number)}
  onUp:{if(moment)cmd("loopUp",heldKey);moment=false}
  Glyph{x:34;y:6;width:15;name:"scan-line";visible:padKey.isLoop&&s.wallLoop===padKey.number}
  Num{x:10;y:7;text:("0"+(padKey.number+1)).slice(-2);color:padKey.on||padKey.pressed?ink:padKey.pending?gold:dim;font.pixelSize:13}
  Glyph{visible:!padKey.isLoop;name:padKey.isLoop?"":lookIcons[padKey.number];anchors.right:parent.right;anchors.rightMargin:10;y:8;width:17;opacity:padKey.on? 0.45:.76}
  Row{x:10;y:padKey.height<70?25:30;visible:padKey.isLoop;spacing:2
   Repeater{model:8
    Rectangle{width:7;height:5;radius:0;property var motif:s.motifs&&padKey.isLoop?s.motifs[padKey.number]:null
     color:padKey.on||padKey.pressed?ink:paper;opacity:motif?(.12+.22*motif[index]):.25}
   }
  }
  Row{x:94;y:padKey.height<70?24:29;visible:padKey.isLoop;spacing:2
   Repeater{model:2;Rectangle{width:10;height:7;color:s.inks&&padKey.isLoop?"#"+s.inks[padKey.number][index]:dim}}
  }
  Row{x:10;y:padKey.height<70?25:31;visible:!padKey.isLoop;spacing:2
   Repeater{model:2;Rectangle{width:19;height:4;color:s.lookInks&&!padKey.isLoop?"#"+s.lookInks[padKey.number][index]:dim}}
  }
  Num{visible:!padKey.isLoop&&padKey.height>90;x:10;y:49;color:padKey.on?ink:dim;font.pixelSize:13;text:s.lookInks&&!padKey.isLoop?moves[s.lookInks[padKey.number][2]]+"  /  "+beats[s.lookInks[padKey.number][3]]:""}
  Num{visible:padKey.isLoop;anchors.right:parent.right;anchors.rightMargin:10;y:7;font.pixelSize:13;color:padKey.on?ink:padKey.pending?gold:dim;text:padKey.pending?"QUEUED":padKey.on?"PLAY":s.loopBars?s.loopBars[padKey.number]+(s.loopBars[padKey.number]===1?" BAR":" BARS"):""}
  Txt{id:caption;x:10;width:parent.width-15;anchors.bottom:parent.bottom;anchors.bottomMargin:padKey.height<70?4:7;text:padKey.isLoop?(s.loopNames?s.loopNames[padKey.number]:""):lookNames[padKey.number];font.pixelSize:16;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12;color:padKey.on||padKey.pressed?ink:paper}
  Rectangle{anchors.bottom:parent.bottom;width:padKey.on&&padKey.isLoop&&s.loopBars?parent.width*((s.loopProgress||{})[padKey.number]||0)/(4*s.loopBars[padKey.number]):parent.width;height:padKey.pending||padKey.on&&padKey.isLoop?3:0;color:padKey.pending?gold:"#17705c"}
 }

 Item{
  width:1600;height:840;anchors.centerIn:parent;scale:Math.min(deck.width/1600,deck.height/840)
  Rectangle{width:1600;height:48;color:"#1a1b1e"
   Row{x:7
    Repeater{model:[0,1,2,3,4,5,7,8,6,9,10]
     Item{width:[88,108,97,111,118,102,102,99,104,121,99][modelData];height:48;property bool active:visuals?modelData===10:screen===modelData
      Rectangle{anchors.fill:parent;color:parent.active?"#303337":nav.containsMouse?"#292b2e":"transparent"}
      Glyph{x:6;y:14;name:pageIcons[modelData];opacity:parent.active?1:.7}
      Txt{x:32;width:parent.width-37;height:48;text:pageNames[modelData];font.pixelSize:15;fontSizeMode:Text.HorizontalFit;minimumPixelSize:13;color:parent.active?paper:dim}
      Rectangle{anchors.bottom:parent.bottom;height:3;width:parent.width;color:mint;visible:parent.active}
      MouseArea{id:nav;anchors.fill:parent;cursorShape:Qt.PointingHandCursor;hoverEnabled:true;onPressed:navigate(modelData,true)}
     }
    }
   }
   Rectangle{x:1181;y:21;width:7;height:7;radius:4;color:s.midi?mint:"#73767c"}
   Txt{x:1195;width:150;height:48;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12;text:"X-Touch   "+(s.midi?banks[s.bank]:"offline");color:dim;font.pixelSize:14}
   Btn{x:1354;y:7;width:65;height:34;label:"Banks";fs:14;on:!visuals&&screen===1&&tab===3;onGo:{navigate(1,true);tab=3}}
   Btn{x:1428;y:6;width:161;height:36;on:outputMenu;accent:lilac;Accessible.name:"DMX output "+route.active
    onGo:{route.scan();route.error="";outputMenu=!outputMenu}
    Rectangle{x:10;y:14;width:8;height:8;radius:4;color:!route.active?rose:route.usb?route.status==="Streaming"?mint:rose:route.ready?mint:"#838992"}
    Txt{x:26;width:117;height:36;font.pixelSize:14;color:parent.on?ink:paper;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12
     text:route.pending?"Switching...":route.usb?"Micro  /  "+(route.status==="Disconnected"?"Lost":route.status):route.active?route.ready?"Art-Net  /  USB ready":"Art-Net  /  DMX":"Check output"}
    Txt{x:141;height:36;font.pixelSize:17;text:outputMenu?"\u2303":"\u2304";color:parent.on?ink:dim}
   }
  }
  Rectangle{y:50;width:1600;height:65;color:"#292b2f"
   Btn{x:12;y:11;width:133;height:43;label:s.show?"Take live":s.live?"Output on":"Go live";on:!!s.live;onGo:cmd("live")}
   Line{x:158;y:9;width:1;height:47}
   Btn{x:173;y:11;width:42;height:43;label:"−";fs:22;tempoKey:true;onGo:cmd("nudgeBpm",-1)}
   Rectangle{x:217;y:11;width:148;height:43;color:field
    Num{x:9;height:43;text:Number(s.bpm||0).toFixed(1);font.pixelSize:29;color:paper}
    Cap{x:104;y:7;text:"BPM";font.pixelSize:11}
    Row{x:103;y:27;spacing:2;Repeater{model:4;Rectangle{width:8;height:6;color:index===Math.floor(s.count)?gold:"#55585c"}}}
   }
   Btn{x:367;y:11;width:42;height:43;label:"+";fs:21;tempoKey:true;onGo:cmd("nudgeBpm",1)}
   Btn{x:416;y:11;width:104;height:43;label:s.taps===1?"Tap again":"Tap BPM";tempoKey:true;accent:gold;onGo:strike("tap")}
   Btn{x:524;y:11;width:91;height:43;label:"Resync";onGo:cmd("sync")}
   Btn{x:619;y:11;width:133;height:43;fs:14;enabled:!!s.qlcBpm;on:!!s.follow&&!!s.qlcBpm
    label:!s.follow?"Follow QLC+":s.audioEnabled&&ioManager.beatType==="INTERNAL"?(s.audioState==="tracking"?"Audio  "+s.qlcBpm:s.audioState==="idle"?"No audio":s.audioState==="retry"?"Reconnecting":"Listening…"):"QLC+  "+(s.qlcBpm||"—");tempoKey:true;onGo:cmd("follow",s.follow?0:1)}
   Line{x:767;y:9;width:1;height:47}
   Row{x:783;y:11;spacing:2;Repeater{model:rates;Btn{width:53;height:43;label:modelData;accent:gold;on:s.rate===index;onGo:cmd("rate",index);fs:17}}}
   Cap{x:1128;y:13;text:"FX BPM";font.pixelSize:11}
   Num{x:1128;y:29;text:String(Math.round(s.bpm*[.25,.5,1,2,4,8][s.rate]*10)/10);font.pixelSize:19;color:gold}
   Btn{x:1215;y:11;width:105;height:43;label:"Clear FX";enabled:sel.length>0;onGo:cmd("clear")}
   Btn{x:1326;y:11;width:112;height:43;label:"Stop all";fg:rose;accent:rose;onGo:cmd("stop")}
   Btn{x:1444;y:11;width:144;height:43;label:s.black?"RESTORE":"BLACKOUT";base:"#562a30";fg:"#ffdadd";accent:rose;on:!!s.black;onGo:cmd("black")}
  }
  Rectangle{visible:!visuals;x:0;y:118;width:310;height:588;color:surface
   Bar{title:"Fixtures";detail:sel.length+" / 8 selected"}
   Repeater{model:8
    Rectangle{id:fx;x:0;y:45+index*34+(index>=4?6:0);width:310;height:33
     property bool chosen:!!(s.mask&(1<<index))
     property bool muted:!s.show&&!!(s.mute&(1<<index))
     property int level:s.meters?s.meters[index]:0
     color:fxMouse.containsMouse?"#404449":chosen?"#30383a":"#202225"
     Rectangle{width:3;height:33;color:mint;visible:fx.chosen}
     Num{x:13;height:33;text:lamp(index);font.pixelSize:15;color:fx.chosen?mint:dim}
     Rectangle{x:50;y:10;width:14;height:14;color:hue(index);radius:1}
     Txt{x:73;width:93;height:33;font.pixelSize:14;color:fx.muted?rose:s.queued&&s.queued[index]>=0?gold:paper;elide:Text.ElideRight
      text:fx.muted?"Muted":route.usb&&index===7&&!s.derby?"FX off":s.show?"Timecode":s.queued&&s.queued[index]>=0?"› "+s.loopNames[s.queued[index]]:running(index)?s.loopNames[s.loops[index]]:s.lanes?(index<4?moves[s.lanes[index].motion]:beats[s.lanes[index].beat]):""}
     Meter{x:169;y:13;width:70;level:fx.level;tone:fx.level>95?gold:mint}
     Num{x:242;height:33;width:48;horizontalAlignment:Text.AlignRight;font.pixelSize:14;color:fx.level?paper:dim;text:fx.level+"%"}
     Rectangle{x:297;width:5;y:7;height:20;color:gold;visible:!!(s.pulse&(1<<index))}
     MouseArea{id:fxMouse;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onPressed:cmd("select",index)}
     Accessible.role:Accessible.CheckBox;Accessible.name:lamp(index);Accessible.checked:chosen
    }
   }
   Rectangle{y:326;width:310;height:42;color:field
    Rectangle{width:3;height:42;color:s.laserOn?rose:rule}
    Btn{x:6;y:2;width:112;height:38;onGo:laserEditor=!laserEditor;base:laserEditor?keyBg:field;Accessible.name:"Laser FX"
     Txt{x:6;y:1;text:"Laser FX   ›";font.pixelSize:14;color:paper}
     Num{x:6;y:20;width:101;text:laserStatus;elide:Text.ElideRight;font.pixelSize:13;color:s.laserOn?rose:dim}
    }
    Btn{x:120;y:4;width:182;height:34;visible:route.usb;label:s.derby?"Derby 5   •   ON":"Derby 5   •   OFF";on:!!s.derby;accent:gold;fs:14
     enabled:!!s.derby||canDerby
     onGo:cmd("derby",!s.derby)}
    Row{x:120;y:4;spacing:3;visible:!route.usb
     Repeater{model:["Off","Auto","Manual"]
      Btn{width:[45,55,72][index];height:34;fs:14;label:modelData;accent:index===1?mint:rose;enabled:!route.usb&&(index!==2||laserReady);on:s.laserMode===index
       onGo:{cmd("laserMode",index);if(index===2)laserEditor=true}}
     }
    }
   }
   Row{x:12;y:374;spacing:3
    Repeater{model:["All","Spots","PARs","None"]
     Btn{width:69;height:36;label:modelData;fs:14;on:s.mask===[255,15,112,0][index];onGo:cmd("group",[0,1,2,7][index])}
    }
   }
   Repeater{model:["Left","Right","Inner","Outer","Odd","Even","Invert"]
    Btn{x:12+72*(index%4);y:413+39*Math.floor(index/4);width:index===6?141:69;height:36;fs:14;label:modelData;on:s.mask===[51,76,6,9,85,170,-1][index];onGo:cmd("group",[5,6,3,4,8,9,10][index])}}
   Rail{x:16;y:496;width:277;enabled:sel.length>0;label:!sel.length?"Select fixtures":same("level",val("level"))?"Intensity":"Intensity   ·   mixed";value:val("level");onEdit:v=>cmd("level",v)}
   Btn{x:12;y:542;width:92;height:37;label:"Mute";enabled:sel.length>0;on:!!s.mask&&(s.mute&s.mask)===s.mask;accent:"#ee8063";onGo:cmd("mute")}
Btn{x:108;y:542;width:92;height:37;label:"Solo";hold:true;enabled:canAccent&&sel.length>0;on:!!s.solo;onGo:cmd("solo",1);onUp:cmd("solo",0)}
Btn{x:204;y:542;width:92;height:37;label:"Unmute";enabled:!!s.mute;onGo:cmd("unmute")}
  }
  Rectangle{visible:!visuals;x:313;y:118;width:828;height:588;color:surface
   Bar{title:screen===1&&tab===3?"X-Touch banks":screen===0?"Performance":pageNames[screen];detail:screen===0?(s.show?song:s.black?"Blackout":s.live?"Live output":"Output stopped"):screen===9?looping?loopString(s.loops):"24 loops":(screen===4||screen===5)&&underLoop?"Base settings   /   AutoLoop active":""}
   Item{x:20;y:43;width:788;height:544
    Item{visible:screen===0;anchors.fill:parent
     Rectangle{y:11;width:514;height:205;color:"#131517";clip:true
      Canvas{id:scope;anchors.fill:parent;renderStrategy:Canvas.Threaded
       onVisibleChanged:if(visible)requestPaint()
       Connections{target:s
        function onBlackChanged(){scope.requestPaint()}
        function onLiveChanged(){scope.requestPaint()}
        function onShowChanged(){scope.requestPaint()}
        function onOutputRGBChanged(){if(scope.visible&&!s.live&&!s.show)scope.requestPaint()}
       }
       onPaint:{
        if(route.usb){
         let c=getContext("2d"); c.reset()
         c.fillStyle="#101519";c.fillRect(0,0,width,161)
         c.strokeStyle="#263239";c.lineWidth=1
         for(let j=0;j<13;j++){
          c.beginPath();c.moveTo(257+(j-6)*34,55);c.lineTo(257+(j-6)*61,159);c.stroke()
         }
         for(let j of [59,72,89,114,151]){
          c.beginPath();c.moveTo(0,j);c.lineTo(514,j);c.stroke()
         }
         c.fillStyle="#49565c";c.fillRect(15,28,484,3)
         if(!s.positions||!s.meters)return
         for(let n=0;n<9;n++){
          let i=rigOrder[n],x=rigX[n],y=i<4?47:42
          if(i<0)continue
          let level=s.black||(!s.live&&!s.show)||!online||route.status!=="Streaming"?0:Math.sqrt(s.meters[i]/100)
          if(i===7&&whitePulse)level=1
          if(!level)continue
          let origin=i===7 && whitePulse?"#ffffff":rigColor(i)
          let end=i<4?Math.max(9,Math.min(505,x+s.positions[i][0]*3.35)):x+(x-257)*.12
          let endY=i<4?Math.min(154,Math.max(61,101-s.positions[i][1]*.83)):139
          let w=i<4?9:48
          c.globalAlpha=level*.84
          if(i===7){
           c.strokeStyle=origin;c.lineWidth=2
           for(let k=-3;k<=3;k++){
            c.beginPath();c.moveTo(x,42);c.lineTo(x+k*22,141-Math.abs(k)*5);c.stroke()
           }
          }else{
           let g=c.createLinearGradient(x,y,end,endY)
           g.addColorStop(0,origin);g.addColorStop(1,"transparent")
           c.fillStyle=g;c.beginPath();c.moveTo(x-3,y);c.lineTo(x+3,y);c.lineTo(end+w,endY);c.lineTo(end-w,endY);c.closePath();c.fill()
           c.strokeStyle=origin;c.lineWidth=1.2
           if(i<4){c.beginPath();c.moveTo(x,y);c.lineTo(end,endY);c.stroke()}
           c.beginPath();c.ellipse(end-w,endY-3,w*2,6);c.stroke()
          }
         }
         c.globalAlpha=1
         return
        }
        let c=getContext("2d");c.reset();c.scale(width/788,height/261)
        c.strokeStyle="#25282b";c.lineWidth=1
        for(let j=0;j<=16;j++){c.beginPath();c.moveTo(394+(j-8)*30,40);c.lineTo(394+(j-8)*57,253);c.stroke()}
        for(let j=0;j<10;j++){let h=40+Math.pow(j/9,1.5)*212;c.beginPath();c.moveTo(0,h);c.lineTo(788,h);c.stroke()}
        c.setLineDash([4,5]);c.strokeStyle="#525559";c.beginPath();c.moveTo(394,34);c.lineTo(394,253);c.stroke();c.setLineDash([])
        if(!s.positions||!s.meters)return
        for(let i=0;i<8;i++){
         let x=[154,314,474,634,230,358,430,558][i],y=i<4?47:63
         let origin=hue(i),level=Math.sqrt(Math.min(1,s.meters[i]/75))
         let end=i<4?Math.max(12,Math.min(776,x+s.positions[i][0]*5.1)):x+(i-5.5)*40
         let endY=i<4?Math.min(209,Math.max(97,156+s.positions[i][1]*1.37)):140
         let w=i<4?9+s.lanes[i].zoom*.56:68
         c.globalAlpha=level*.84
         let g=c.createLinearGradient(x,y,end,endY)
         g.addColorStop(0,origin);g.addColorStop(1,"transparent")
         c.fillStyle=g;c.beginPath();c.moveTo(x-3,y);c.lineTo(x+3,y);c.lineTo(end+w,endY);c.lineTo(end-w,endY);c.closePath();c.fill()
         if(i<4){
          c.globalAlpha=.18+level*.8;c.strokeStyle=origin;c.lineWidth=1.5;c.beginPath();c.moveTo(x,y);c.lineTo(end,endY);c.stroke()
          c.beginPath();c.ellipse(end-w,endY-5,w*2,10);c.stroke()
         }
         c.globalAlpha=1;c.fillStyle=origin;c.fillRect(x-7,y-4,14,8)
        }
       }
      }
      Repeater{model:route.usb?9:0
       Item{
        property int lane:rigOrder[index]
        property bool selected:lane>=0 && !!(s.mask&(1<<lane))
        property bool lit:lane<0?operatorPanel.sending:!!(online && route.status==="Streaming" && (s.live||s.show) && !s.black && s.meters && (s.meters[lane] || (lane===7&&whitePulse)))
        x:rigX[index];y:0
        Num{x:-21;y:5;width:42;height:18;horizontalAlignment:Text.AlignHCenter;text:rigNames[index];font.pixelSize:11;color:lane<0?rose:selected?mint:dim}
        Rectangle{x:-9;y:27;width:18;height:lane>=0&&lane<4?21:15;radius:lane===7||lane<0?2:7
         color:"#151b21";border.color:selected?mint:"#637279"
         Rectangle{width:10;height:9;radius:4;anchors.horizontalCenter:parent.horizontalCenter;anchors.bottom:parent.bottom;anchors.bottomMargin:2;color:lit?(lane===7&&whitePulse?"#ffffff":rigColor(lane)):"#343d44"}
        }
       }
      }
      Repeater{model:7
       Rectangle{visible:!route.usb&&!!s.laserOn
        property var beam:s.laserRays&&s.laserRays[index]?s.laserRays[index]:[0,0,0]
        property real dx:beam[0]*110
        property real dy:64+beam[1]*25
        x:256;y:36;width:1.75;height:Math.sqrt(dx*dx+dy*dy)
        transformOrigin:Item.Top;rotation:-Math.atan2(dx,dy)*180/Math.PI
        color:"#ff344a";opacity:Math.min(1,Math.sqrt(beam[2]/150))
       }
      }
      Timer{running:!visuals&&screen===0&&!laserEditor&&online&&(!!s.live||!!s.show);repeat:true;interval:50;onTriggered:scope.requestPaint()}
      Cap{visible:!route.usb;x:10;y:11;text:"AIM";font.pixelSize:12}
      Num{visible:!route.usb;x:286;y:10;width:215;horizontalAlignment:Text.AlignRight;font.pixelSize:13;color:s.black?rose:dim;text:s.black?"BLACKOUT":s.show?"TIMECODE":s.frozen?"HOLD":pinned?"PIN":"XY"}
      Repeater{model:route.usb?0:4;Num{x:90+index*104.4;y:11;text:lamp(index);font.pixelSize:12;color:dim}}
      Txt{anchors.centerIn:parent;visible:!!s.show;text:song;font.pixelSize:23}
      MouseArea{anchors.fill:parent;cursorShape:Qt.PointingHandCursor;onClicked:navigate(3,true)}
      Row{x:8;y:166;spacing:3;Repeater{model:["Near","Mid","Far","Level","Air"]
       Btn{width:72;height:32;label:modelData;fs:14;enabled:heads.length>0;on:heads.length>0&&!!s.centers&&s.centers.every((c,j)=>!(s.mask&(1<<j))||c[1]===[-32,-18,-10,0,20][index]);onGo:cmd("zone",index)}
      }}
      Btn{x:387;y:166;width:119;height:32;label:"Positions   ›";fs:14;onGo:navigate(3,true)}
     }
     Item{x:530;y:11;width:258;height:205
      Cap{y:7;text:paintLoop?"LOOP COLOR":"COLOR"}
      Btn{x:148;width:110;height:30;label:"Palette   ›";fs:14;fg:mint;base:surface;onGo:navigate(2,true)}
      Row{y:37;spacing:4
       Repeater{model:["a","b"]
        Btn{width:63;height:34;label:"     "+modelData.toUpperCase();on:s.side===modelData;onGo:cmd("side",modelData)
         Rectangle{x:9;y:9;width:16;height:16;color:"#"+val(modelData,"000000");border.width:1;border.color:"#66ffffff"}
        }}
       Btn{width:124;height:34;label:paintLoop?"Artist colors":"Play "+(s.side||"a").toUpperCase();fs:14;enabled:sel.length>0;on:paintLoop?s.loopColors===0:same("blend",s.side==="a"?0:1);onGo:paintLoop?cmd("loopColors",0):cmd("blend",s.side==="a"?0:1)}
      }
      Repeater{model:8
       Btn{x:index*32.6;y:78;width:29;height:34;enabled:sel.length>0;Accessible.name:s.colors?"Choose color "+s.colors[index]:"Color";base:s.colors?"#"+s.colors[index]:ink;onGo:{cmd("color",s.colors[index]);if(!paintLoop)cmd("blend",s.side==="a"?0:1)}
        Rectangle{anchors.centerIn:parent;width:14;height:14;radius:7;color:ink;border.width:3;border.color:"white";visible:!!s.colors&&same(s.side,s.colors[index])}
       }}
      Cap{y:133;text:"LOOP LAUNCH"}
      Choices{y:166;span:258;tall:32;field:"loopQuant";items:["Now","Beat","Bar"]}
     }
     Cap{y:232;text:"AUTOLOOPS"}
     Txt{x:108;y:229;width:370;elide:Text.ElideRight;text:queuedAny?"Queued   "+loopString(s.queued):looping?loopString(s.loops):"Ready";font.pixelSize:14;color:queuedAny?gold:dim}
     Repeater{model:["01 – 12","13 – 24"]
      Btn{x:486+index*85;y:222;width:82;height:33;label:modelData;fs:14;on:s.loopBank===index;onGo:cmd("loopBank",index)}}
     Btn{x:660;y:222;width:128;height:33;label:"All loops   ›";base:surface;fg:mint;onGo:navigate(9,true)}
     Repeater{model:12;Pad{x:index%6*132;y:259+65*Math.floor(index/6);width:128;height:61;number:(s.loopBank||0)*12+index;isLoop:true}}
     Cap{y:397;text:"PERFORMANCE LOOKS"}
     Btn{x:660;y:388;width:128;height:32;label:"Playbacks   ›";base:surface;fg:mint;onGo:navigate(8,true)}
     Repeater{model:12;Pad{x:index%6*132;y:422+60*Math.floor(index/6);width:128;height:56;number:index}}
    }
    Item{visible:screen===1&&tab!==3;anchors.fill:parent
     Repeater{model:8
      Rectangle{x:index*98.5;y:15;width:96;height:438;color:field
       Rectangle{width:96;height:4;color:hue(index)}
       Btn{y:8;x:5;width:86;height:36;label:lamp(index);on:!!(s.mask&(1<<index));onGo:cmd("select",index)}
       Fader{y:57;height:313;value:s.lanes?s.lanes[index].level:0;level:s.meters?s.meters[index]:0;onEdit:v=>cmd("strip",[index,v])}
       Btn{x:5;y:388;width:86;height:40;label:"Hit";hold:true;enabled:canAccent;on:!!s.held&&s.held.includes(index);onGo:cmd("flash",[index,1]);onUp:cmd("flash",[index,0])}
      }
     }
     Btn{x:177;y:476;width:416;label:"Wookie 200 R   /   "+laserStatus+"    ›";fg:s.laserOn?rose:paper;onGo:laserEditor=true}
     Btn{y:476;width:166;label:"X-Touch banks";onGo:tab=3}
     Btn{x:606;y:476;width:182;label:resetTimer.running?"Confirm reset":"Reset rig";on:resetTimer.running;accent:rose;fg:rose;onGo:{if(resetTimer.running){resetTimer.stop();cmd("reset")}else resetTimer.start()}}
    }
    Item{visible:screen===8;anchors.fill:parent
     Repeater{model:12;Pad{x:198*(index%4);y:10+101*Math.floor(index/4);number:index;width:193;height:96}}
     Cap{y:325;text:"PLAYBACKS"}
     Num{x:490;y:325;width:295;horizontalAlignment:Text.AlignRight;font.pixelSize:14;color:dim;text:"X-TOUCH   /   BANK 04"}
     Repeater{model:8
      Rectangle{x:(index%4)*198;y:354+94*Math.floor(index/4);width:193;height:89;color:field
       Btn{width:193;height:37;fs:15;label:s.slots?lookNames[s.slots[index]]:"";on:s.slot===index;enabled:sel.length>0&&!s.show;onGo:cmd("slot",index)}
       Rail{x:10;y:40;width:173;label:"Level";value:s.play?s.play[index]:0;onEdit:v=>cmd("play",[index,v])}
      }}
    }
    Item{visible:screen===9;anchors.fill:parent
     Repeater{model:24;Pad{x:132*(index%6);y:16+81*Math.floor(index/6);width:128;height:77;number:index;isLoop:true}}
     Row{y:357;spacing:3
      Repeater{model:5;Btn{width:72;height:40;label:rates[index];on:s.loopRate===index;accent:gold;onGo:cmd("loopRate",index)}}
      Item{width:14;height:1}
      Repeater{model:["Artist","A / B","Forward","Reverse"]
       Btn{width:96;height:40;label:modelData;fs:14;on:(index<2?s.loopColors:s.loopReverse)===index%2;onGo:cmd(index<2?"loopColors":"loopReverse",index%2)}
      }
     }
     Repeater{model:["loopEnergy","loopSize","loopPhase","loopFade","loopRelease"]
      Rail{x:4+158*index;y:420;width:143;label:["Energy","Size","Phase","Fade","Release"][index];limit:index>=3?1600:100;minimum:index===3?100:0;suffix:index>=3?" ms":"%";value:s[modelData]||0;onEdit:v=>cmd(modelData,v)}
     }
     Btn{y:481;width:185;label:"Restore loop aim";enabled:pinned;onGo:cmd("loopAim")}
     Btn{x:191;y:481;width:185;label:"Edit colors";onGo:navigate(2,true)}
     Btn{x:382;y:481;width:185;label:"Laser FX   ·   "+laserStatus+"   ›";fg:s.laserOn?rose:paper;onGo:laserEditor=true}
     Btn{x:573;y:481;width:211;fs:14;label:!s.wallLinked?"Wall   /   unlinked":s.wallNext?"Wall   →   "+s.wallNext:s.wallScene?"Wall   /   "+s.wallScene:"Link LED wall";on:!!s.wallLinked;accent:s.wallNext?gold:mint;onGo:cmd("wall",["linkLoops",s.wallLinked?0:1])}
    }
    Item{visible:screen===2;anchors.fill:parent
     Item{x:-10;y:-3;width:410;height:550;enabled:sel.length>0;opacity:enabled?1:.5
        Txt{x:20;y:16;text:paintLoop?"Loop color":"Color";font.pixelSize:21}
   Repeater{model:["a","b"]
    Btn{x:208+93*index;y:14;width:86;height:38;label:"     "+modelData.toUpperCase();on:s.side===modelData;onGo:cmd("side",modelData)
     Rectangle{x:15;y:10;width:18;height:18;radius:2;color:"#"+val(modelData,"000000");border.width:1;border.color:"#66ffffff"}
    }
   }
   Repeater{model:16
    Btn{x:19+47*(index%8);y:70+47*Math.floor(index/8);width:43;height:38;Accessible.name:s.colors?"Choose color "+s.colors[index]:"Color";base:s.colors?"#"+s.colors[index]:ink
     border.width:s.colors&&same(s.side,s.colors[index])?3:0;border.color:index===0?mint:"white";onGo:cmd("color",s.colors[index])
     Rectangle{anchors.centerIn:parent;width:16;height:16;radius:8;color:ink;visible:!!s.colors&&!!same(s.side,s.colors[index])
      Rectangle{anchors.centerIn:parent;width:8;height:8;radius:4;color:"white"}}
    }
   }
   Repeater{model:3
    Rail{x:23;y:178+49*index;width:364;label:["Red","Green","Blue"][index];limit:255;suffix:"";tone:["#ff7789","#62eaa4","#72a2ff"][index]
     value:parseInt(val(s.side,"000000").slice(2*index,2*index+2),16);onEdit:v=>cmd("rgb",[index,v])}
   }
   Btn{x:19;y:335;width:100;height:40;label:storeMode?"Pick slot":"Save color";fs:14;on:storeMode;onGo:storeMode=!storeMode}
   Repeater{model:6
    Btn{x:130+44*index;y:335;width:38;height:40;Accessible.name:(storeMode?"Save color ":"Recall color ")+(index+1);base:s.saved?"#"+s.saved[index]:ink;border.width:storeMode?2:0;border.color:"white"
     onGo:{if(storeMode){cmd("save",index);storeMode=false}else cmd("color",s.saved[index])}}
   }
   Btn{x:207;y:383;width:184;height:32;visible:paintLoop&&s.loopColors!==0;label:"Restore loop colors";fs:14;fg:mint;onGo:cmd("loopColors",0)}
   Cap{x:19;y:395;text:paintLoop?(s.loopColors===-1?"MIXED PALETTE":"LOOP PALETTE"):"COLOR PATTERN";color:mint}
   Row{x:19;y:422;spacing:4;visible:paintLoop
    Repeater{model:["Artist","A / B","Solid A","Solid B"]
     Btn{width:90;height:40;fs:15;label:modelData;on:s.loopColors===index
      onGo:{if(index>=2)cmd("side",index===2?"a":"b");cmd("loopColors",index)}}
    }
   }
   Choices{x:19;y:422;visible:!paintLoop;items:["A","B","Pairs","Wave","Drift"];span:372;field:"blend"}
   Rail{x:23;y:482;width:364;label:"Color fade";value:val("fade");onEdit:v=>cmd("fade",v)}
     }
     Line{x:412;y:14;width:1;height:512}
     Cap{x:438;y:26;text:"COLOR PAIRS"}
     Repeater{model:["Ice","Sunset","Lagoon","Neon","Flame","Halo","UV","Jade"]
      Btn{x:438+(index%2)*176;y:61+74*Math.floor(index/2);width:170;height:68;enabled:sel.length>0;label:modelData
       property var pair:[[3,2],[4,1],[7,3],[6,2],[1,4],[0,4],[5,6],[3,7]][index]
       on:!!s.colors&&sel.every(l=>l.blend>=2)&&same("a",s.colors[pair[0]])&&same("b",s.colors[pair[1]])
       onGo:{cmd("pair",index);cmd("blend",2)}
       Rectangle{x:10;y:53;width:75;height:6;color:s.colors?"#"+s.colors[parent.pair[0]]:ink}
       Rectangle{x:85;y:53;width:75;height:6;color:s.colors?"#"+s.colors[parent.pair[1]]:ink}
      }}
     Cap{x:438;y:379;text:"COLOR SPEED"}
     Choices{x:438;y:410;field:"crate";items:["Link","¼","½","1","2","4","8"];span:346;tall:43;enabled:sel.length>0}
     Btn{x:438;y:479;width:166;label:"Spots";on:s.mask===15;onGo:cmd("group",1)}
     Btn{x:610;y:479;width:174;label:"PARs";on:s.mask===112;onGo:cmd("group",2)}
    }
    Item{visible:screen===4;anchors.fill:parent
     Cap{y:21;text:"MOTION PATH"}
     Btn{x:578;y:9;width:207;height:40;visible:underLoop;label:"Release selected loops";fg:mint;onGo:cmd("loopOff")}
     Repeater{model:13
     Btn{
      id:moveBtn
      x:113*(index%7);y:55+89*Math.floor(index/7);width:108;height:84;accent:lilac;on:same("motion",index);onGo:cmd("motion",index);enabled:heads.length>0
      Accessible.name:moves[index]
      Txt{x:2;y:47;height:31;width:104;horizontalAlignment:Text.AlignHCenter;text:moves[index];font.pixelSize:14;fontSizeMode:Text.HorizontalFit;minimumPixelSize:12;color:moveBtn.on||moveBtn.pressed?ink:"#edf1ff"}
      Canvas{x:39;y:12;width:29;height:29;scale:1.25;property bool active:moveBtn.on||moveBtn.pressed;onActiveChanged:requestPaint()
       onPaint:{
        let c=getContext("2d");c.reset();c.strokeStyle=active?"#19162d":"#8fc5e4";c.lineWidth=1.85;c.lineCap="round"
        for(let l=0;l<([2,7,8,10,11].includes(index)?2:1);l++){
         c.beginPath()
         for(let j=0;j<=42;j++){
          let t=j/42,a=t*Math.PI*2,X=t*20-10,Y=0
          if(index===0){X=t*2;Y=0;c.lineWidth=5}
          if(index===1)Y=-4+X*X/16
          if(index===2)Y=(l?1:-1)*4*Math.cos(a*.5)
          if(index===3){X=10*Math.cos(a);Y=10*Math.sin(a)}
          if(index===4){X=11*Math.sin(a);Y=7*Math.sin(2*a)}
          if(index===5)Y=7*Math.sin(a)
          if(index===6)Y=5*Math.cos(a*2)
          if(index===7)Y=(l?1:-1)*(2+7*t)
          if(index===8)Y=(l?1:-1)*X*.78
          if(index===9){Y=X;X=0}
          if(index===10)Y=(l?1:-1)*4
          if(index===11){Y=X*.5+(l?1:-1)*4}
          if(index===12){X=11*Math.cos(a);Y=6*Math.sin(a)}
          if(j===0)c.moveTo(14.5+X,14.5+Y);else c.lineTo(14.5+X,14.5+Y)
         }c.stroke()
        }
       }
      }
     }
    }
    
     Btn{x:678;y:144;width:107;height:84;label:s.frozen?"Release":"Freeze";glyph:"pause";on:!!s.frozen;onGo:cmd("freeze")}
     Cap{y:245;text:"SEQUENCE"}
     Choices{y:272;field:"order";items:["Left first","Right first","Center out","Edges in"];span:464;enabled:heads.length>0}
     Btn{x:478;y:272;width:150;label:"Mirror";on:same("mirror",1);onGo:cmd("mirror",on?0:1);enabled:heads.length>0}
     Btn{x:634;y:272;width:151;label:"Reverse";on:same("reverse",1);onGo:cmd("reverse",on?0:1);enabled:heads.length>0}
     Cap{y:342;text:"FORMATION"}
     Choices{y:370;span:786;items:forms;field:"aim";enabled:heads.length>0}
     Cap{y:446;text:"MOVEMENT SPEED"}
     Choices{y:475;field:"mrate";items:["Global","¼×","½×","1×","2×","4×","8×"];span:786;tall:51;enabled:heads.length>0}
    }
    Item{visible:screen===5;anchors.fill:parent
     Cap{y:20;text:"RHYTHM PATTERN"}
     Btn{x:578;y:6;width:207;height:40;visible:underLoop;label:"Release selected loops";fg:mint;onGo:cmd("loopOff")}
     Repeater{model:10
     Btn{
      id:rhythmBtn
      x:158*(index%5);y:52+75*Math.floor(index/5);width:153;height:70;accent:gold;on:same("beat",index);onGo:cmd("beat",index);enabled:sel.length>0
      property int lit:[0,3,6,1,8,9,15,2,5,12][index]
      Accessible.name:beats[index]
      Row{x:43;y:11;spacing:5
       Repeater{model:4;Rectangle{width:13;height:21;radius:2;opacity:(rhythmBtn.lit>>index)&1?1:.22;color:rhythmBtn.on||rhythmBtn.pressed?ink:gold}}
      }
      Txt{anchors.horizontalCenter:parent.horizontalCenter;y:40;text:beats[index];font.pixelSize:14;color:parent.on||parent.pressed?ink:"#edf1ff"}
     }
    }
    
     Cap{y:212;text:"CHASE ORDER"}
     Choices{y:238;field:"beatOrder";items:["Left first","Right first","Center out","Edges in"];span:460;enabled:sel.length>0;tone:gold}
     Rail{x:483;y:239;width:295;label:"Rhythm phase";tone:gold;value:val("beatPhase");onEdit:v=>cmd("beatPhase",v)}
     Cap{y:306;text:"RHYTHM SPEED"}
     Choices{y:334;field:"brate";items:["Global","¼×","½×","1×","2×","4×","8×"];span:786;enabled:sel.length>0;tone:gold}
     Row{y:402;spacing:4
      Repeater{model:8
       Btn{width:95;height:44;label:lamp(index);fs:14;on:!!(s.mask&(1<<index));onGo:cmd("select",index)
        Meter{x:5;y:35;width:85;height:6;tone:hue(index);level:s.meters?s.meters[index]:0}
       }}
     }
     Line{y:458;width:788}
     Cap{y:480;text:"SUPERFLY XS"}
     Btn{x:0;y:511;width:234;height:32;fs:14;label:s.fxStrobe?"Strobe · Sync FX":"Strobe · FX dark";on:!!s.fxStrobe;accent:gold;onGo:cmd("fxStrobe",!s.fxStrobe)}
     Txt{x:247;y:511;width:178;height:32;verticalAlignment:Text.AlignVCenter;text:"Fast white lead";font.pixelSize:15;color:dim}
     Repeater{model:["0 ms","25 ms","50 ms"]
      Btn{x:427+index*120;y:511;width:115;height:32;fs:14;label:modelData;enabled:!!s.fxStrobe;on:s.fxLead===index;onGo:cmd("fxLead",index)}}
     Btn{x:160;y:464;width:145;height:42;label:s.derby?"FX ON":"FX OFF";enabled:!!s.derby||canDerby;on:!!s.derby;onGo:cmd("derby",!s.derby)}
     Repeater{model:["Static","Slow","Fast"]
      Btn{x:310+index*120;y:464;width:115;height:42;label:modelData;enabled:!!s.derby;on:s.derbyIndex===[64,140,200][index];onGo:cmd("derbyIndex",[64,140,200][index])}}
     Btn{x:670;y:464;width:115;height:42;label:"FX only";on:s.mask===128;onGo:{cmd("group",7);cmd("select",7)}}
    }
    Item{visible:screen===3;anchors.fill:parent
     Choices{x:0;y:9;span:786;items:forms;field:"aim";enabled:heads.length>0}
     
    Cap{x:18;y:72;visible:!pinned;text:heads.length?"SPOT POSITION":"SELECT SPOTS"}
    Btn{x:18;y:61;width:182;height:35;visible:pinned;label:"Restore loop aim";fg:mint;onGo:cmd("loopAim")}
    Btn{x:210;y:61;width:190;height:35;label:s.direct&&!s.darkMove?"XY  /  Fast":"XY  /  Move speed";on:!!s.direct&&!s.darkMove;enabled:!!s.preview&&!s.darkMove;onGo:cmd("direct")}
    Btn{x:418;y:61;width:107;height:35;label:"Center";enabled:heads.length>0;onGo:{cmd("spread",0);cmd("xy",[0,0])}}
    Btn{x:531;y:61;width:106;height:35;label:"Freeze";on:!!s.frozen;onGo:cmd("freeze")}
    Btn{x:643;y:61;width:125;height:35;label:"Move dark";on:!!s.darkMove;onGo:cmd("darkMove")}
    Rectangle{id:pad
     property real localX:0
     property real localY:0
     property int releaseId:0
     readonly property bool tracking:padMouse.pressed||(online&&releaseId>acknowledged)
     readonly property real pan:tracking?localX:heads.length&&s.centers?s.centers[firstSpot][0]:0
     readonly property real tilt:tracking?localY:heads.length&&s.centers?s.centers[firstSpot][1]:0
     x:18;y:110;width:382;height:245;color:"#141619";border.color:"#41464b";clip:true
     Rectangle{y:94;width:parent.width;height:151;color:"#22292e"}
     Repeater{model:11;Rectangle{x:(index+1)*31.83;width:1;height:245;color:index===5?"#60666a":"#34383b"}}
     Repeater{model:10;Rectangle{y:(index+1)*22.27;width:382;height:1;color:"#393f44"}}
     Rectangle{y:93;width:382;height:1;color:"#879296"}
     Repeater{model:["AIR","HORIZON","FAR","MID","NEAR","FLOOR"]
      Cap{x:9;y:[6,75,105,126,158,222][index];text:modelData;font.pixelSize:11;color:"#899294"}}
     Repeater{model:4
      Item{
       x:s.positions?Math.min(378,Math.max(4,191+s.positions[index][0]*382/120)):191
       y:s.positions?Math.min(241,Math.max(4,(42-s.positions[index][1])*245/110)):94
       opacity:(s.mask>>index)&1?1:.32
       Rectangle{x:-3;y:-3;width:7;height:7;color:lilac}
       Txt{x:index>=2?4:-12;y:index%2?5:-22;text:route.usb?lamp(index):index+1;font.family:"Consolas";font.pixelSize:13;color:lilac}
      }
     }
     Rectangle{x:191+pad.pan*382/120-7.5;y:(42-pad.tilt)*245/110-7.5;width:15;height:15;color:"transparent";border.color:"white";visible:heads.length>0}
     MouseArea{id:padMouse;anchors.fill:parent;cursorShape:Qt.CrossCursor;enabled:heads.length>0;preventStealing:true
      function aimAt(x,y){
       pad.localX=Math.min(60,Math.max(-60,120*x/width-60))
       pad.localY=Math.min(42,Math.max(-68,42-110*y/height))
       cmd("xy",[Math.round(pad.localX*10)/10,Math.round(pad.localY*10)/10])
      }
      function finish(){pad.releaseId=submitted;endDrag()}
      onPressed:m=>{beginDrag();aimAt(m.x,m.y)}
      onPositionChanged:m=>{if(pressed)aimAt(m.x,m.y)}
      onReleased:m=>{aimAt(m.x,m.y);finish()}
      onCanceled:finish()
     }
    }
    Row{x:18;y:363;spacing:4
     Repeater{model:["Near","Mid","Far","Level","Air","High"]
      Btn{width:60;height:38;label:modelData;fs:14;enabled:heads.length>0;on:heads.length>0&&!!s.centers&&s.centers.every((c,j)=>!(s.mask&(1<<j))||c[1]===[-32,-18,-10,0,20,37][index]);onGo:cmd("zone",index)}}
    }
    Row{x:18;y:413;spacing:4
     Repeater{model:["Pan −","Pan +","Tilt −","Tilt +"]
      Btn{width:92;height:36;label:modelData;fs:14;enabled:heads.length>0;onGo:cmd("nudge",[[-1,0],[1,0],[0,-1],[0,1]][index])}}
    }
    Txt{x:422;y:111;font.family:"Consolas";font.pixelSize:18;color:mint;text:heads.length?"PAN "+pad.pan.toFixed(1)+"°    TILT "+pad.tilt.toFixed(1)+"°":"—"}
    Repeater{model:["spread","slew","zoom","edge"]
     Rail{x:426;y:149+53*index;width:332;enabled:heads.length>0&&(!route.usb||index<2);label:["Fan  /  cross","Move speed","Zoom","Edge focus"][index];limit:index===0?70:100;zero:index===0?35:0;suffix:index===0?"°":"%";value:(index===0&&s.loops&&s.loops[firstSpot]>=0&&s.loopAim?(s.loopAim[firstSpot].spread||0):val(modelData))+zero;onEdit:v=>cmd(modelData,v-zero)}}
    Cap{x:421;y:366;text:"GOBO    /    WHEEL 1"}
    Choices{x:419;y:405;field:"gobo";span:349;items:route.usb?((s.mask&9)?["Open","G1"]:["Open","G1","G2","G3","G4","G5"]):["Open","Ray","Sky","Tribal","Rock","Ice"];enabled:heads.length>0}
    Cap{x:18;y:467;text:"POSITION MEMORY"}
    Btn{x:419;y:452;width:349;height:34;visible:route.usb;fs:14
     label:operatorPanel.hasPosition?"Wookie · Load position cue":"Wookie · Position cue"
     onGo:laserEditor=true}
    Btn{x:18;y:491;width:113;height:42;label:writePos?"Pick slot":"Store";on:writePos;onGo:writePos=!writePos}
    Repeater{model:6
     Btn{x:140+105*index;y:491;width:99;height:42;label:s.labels&&s.labels[index]?s.labels[index]:"P 0"+(index+1);fs:14;fg:s.stored&&s.stored.pos[index]?mint:dim;enabled:writePos||!!(s.stored&&s.stored.pos[index]);onGo:{cmd(writePos?"storePos":"recallPos",index);writePos=false}}}
    }
    Item{visible:screen===6;anchors.fill:parent
     Cap{x:0;y:17;text:"TIMECODE PLAYBACK"}
     Txt{x:226;y:12;width:552;height:26;color:gold;visible:!!s.mediaErrors&&Object.keys(s.mediaErrors).length>0;text:"Restore the original WAV and restart to enable the affected show."}
    Repeater{model:[61,161]
     Rectangle{id:track;x:0;y:46+index*77;height:73;width:788;color:field
      property bool playing:s.show===modelData
      readonly property string problem:s.mediaErrors?s.mediaErrors[modelData]||"":""
      readonly property int elapsed:playing?Math.floor((s.showMs||0)/1000):0
      property var values:[[5, 6, 6, 6, 6, 6, 7, 11, 12, 14, 7, 12, 11, 11, 13, 14, 9, 10, 9, 16, 14, 12, 15, 14, 11, 14, 15, 16, 13, 16, 15, 15, 7, 20, 22, 21, 22, 21, 22, 21, 21, 22, 20, 22, 22, 21, 21, 22, 21, 23, 21, 22, 23, 21, 22, 22, 23, 22, 23, 20, 17, 16, 16, 9, 14, 13, 14, 15, 14, 13, 15, 12, 18, 15, 14, 17, 16, 14, 15, 17, 18, 16, 18, 15, 15, 14, 17, 17, 17, 17, 17, 17, 17, 21, 21, 20, 21, 20, 21, 22, 21, 21, 20, 21, 21, 20, 22, 22, 22, 22, 21, 22, 22, 21, 21, 23, 23, 22, 23, 14, 7, 7, 7, 6, 4, 2, 1, 0, 0, 0], [8, 8, 8, 7, 7, 7, 5, 4, 7, 6, 6, 6, 6, 7, 7, 4, 8, 11, 11, 11, 11, 11, 11, 10, 11, 11, 12, 11, 11, 12, 11, 11, 9, 11, 10, 9, 9, 10, 10, 10, 6, 7, 7, 19, 22, 23, 22, 22, 22, 22, 22, 22, 23, 22, 22, 22, 23, 20, 5, 2, 7, 8, 8, 8, 7, 8, 6, 6, 7, 7, 7, 7, 7, 7, 7, 5, 9, 11, 11, 11, 11, 11, 11, 11, 12, 11, 11, 11, 12, 13, 12, 12, 9, 5, 4, 3, 2, 3, 3, 4, 3, 10, 9, 9, 8, 10, 9, 8, 6, 19, 22, 22, 23, 23, 22, 22, 22, 22, 23, 22, 23, 23, 23, 22, 22, 10, 1, 1, 1, 0]][index]
      Rectangle{width:3;height:73;color:track.playing?mint:rule}
      Txt{x:17;y:12;text:index?"Save The World":"Faded";font.pixelSize:18;color:track.playing?mint:paper}
      Txt{x:17;y:39;text:index?"WINSON":"Alan Walker";color:dim;font.pixelSize:14}
      Canvas{x:202;y:12;width:391;height:49;onPaint:{
       let c=getContext("2d");c.reset();c.fillStyle="#a5b1bd"
       for(let i=0;i<130;i++){let h=track.values[i];c.fillRect(3*i,24-h,2,h*2+1)}
      }}
      Rectangle{x:202;y:64;height:3;width:391;color:rule;visible:track.playing
       Rectangle{height:3;color:mint;width:parent.width*Math.min(1,(s.showMs||0)/(index?195140:212427))}}
      Num{x:605;height:73;text:track.playing?Math.floor(track.elapsed/60)+":"+("0"+track.elapsed%60).slice(-2):index?"3:15":"3:32";color:track.playing?mint:dim}
      Btn{x:670;y:12;width:105;height:49;enabled:!track.problem||track.playing;label:track.playing?"Stop":track.problem||"Play";on:track.playing;accent:mint;onGo:track.playing?cmd("stop"):cmd("show",modelData)}
     }
    }
    Cap{x:0;y:239;text:"SCENE MEMORY"}
    Btn{x:291;y:222;width:181;label:"Recall last mix";enabled:!!s.resume&&!s.live&&!s.show;onGo:cmd("resumeRig")}
    Btn{x:478;y:222;width:153;label:writeCue?"Pick slot":"Store look";on:writeCue;onGo:writeCue=!writeCue}
    Btn{x:637;y:222;width:151;label:"Swap back";enabled:!!s.previous;onGo:cmd("undo")}
    Repeater{model:8
     Btn{x:198*(index%4);y:280+85*Math.floor(index/4);width:194;height:81;enabled:writeCue||!!(s.stored&&s.stored.scene[index]);on:s.recall===index;onGo:{cmd(writeCue?"storeScene":"recallScene",index);writeCue=false}
      Num{x:11;y:8;font.pixelSize:13;color:parent.on?ink:dim;text:"CUE  0"+(index+1)}
      Txt{x:11;y:43;width:174;elide:Text.ElideRight;text:s.names&&s.names[index]?s.names[index]:"Empty";color:parent.on?ink:paper}
     }}
    Btn{x:0;y:477;width:193;label:"Unmute all";onGo:cmd("unmute")}
    Btn{x:198;y:477;width:193;label:"Stop pulse";enabled:!!s.pulse;onGo:cmd("endPulse")}
    Btn{x:396;y:477;width:193;label:"Freeze motion";on:!!s.frozen;onGo:cmd("freeze")}
    Btn{x:594;y:477;width:193;label:"Clear selected FX";onGo:cmd("clear")}

    }
    Item{visible:screen===7;anchors.fill:parent
     Row{x:20;y:11;spacing:5
      Repeater{model:4;Rectangle{width:181;height:32;color:Math.floor(s.count)===index?gold:field
       Num{anchors.centerIn:parent;text:index+1;color:Math.floor(s.count)===index?ink:dim}
      }}
     }
     
    Cap{x:20;y:70;text:"EFFECT SPEED";color:mint}
    Txt{x:160;y:66;width:412;font.pixelSize:14;color:dim;elide:Text.ElideRight;text:s.audioEnabled?(s.audioDevice||"Windows playback")+"  ·  "+(s.audioState==="tracking"?s.audioBpm+" BPM":s.audioState):"Following the native QLC+ clock"}
    Btn{x:578;y:58;width:188;height:34;fs:14;label:"Windows audio";on:!!s.audioEnabled;onGo:cmd("audioEnabled",on?0:1)}
    Repeater{model:["Motion","Rhythm","Color"]
     Item{x:20;y:97+index*46
      Txt{y:7;text:modelData;color:[lilac,gold,mint][index]}
      Choices{x:110;span:635;tall:38;enabled:index===0?heads.length>0:sel.length>0;field:["mrate","brate","crate"][index];items:["Global","¼×","½×","1×","2×","4×","8×"];tone:[lilac,gold,mint][index]}
     }
    }
    Cap{x:20;y:245;text:"MOVEMENT";color:lilac}
    Choices{x:20;y:271;field:"order";items:["Left first","Right first","Center out","Edges in"];span:447;enabled:heads.length>0;tone:lilac}
    Btn{x:480;y:271;width:136;height:40;label:"Mirror";on:same("mirror",1);onGo:cmd("mirror",on?0:1);accent:lilac;enabled:heads.length>0}
    Btn{x:624;y:271;width:141;height:40;label:"Reverse";on:same("reverse",1);onGo:cmd("reverse",on?0:1);accent:lilac;enabled:heads.length>0}
    Rail{x:24;y:324;width:315;label:"Transition";minimum:100;limit:1800;suffix:" ms";tone:lilac;value:val("transition",420);onEdit:v=>cmd("transition",v);enabled:heads.length>0}
    Txt{x:362;y:335;text:"Easing";font.pixelSize:15}
    Choices{x:422;y:324;field:"easing";items:["Flow","Soft","Snap"];span:343;enabled:heads.length>0;tone:lilac}
    Cap{x:20;y:381;text:"RHYTHM";color:gold}
    Choices{x:20;y:407;field:"beatOrder";items:["Left first","Right first","Center out","Edges in"];span:447;enabled:sel.length>0;tone:gold}
    Rail{x:486;y:407;width:273;label:"Rhythm phase";tone:gold;value:val("beatPhase");onEdit:v=>cmd("beatPhase",v);enabled:sel.length>0}
    Rail{x:24;y:477;width:221;label:"Attack";tone:gold;value:val("attack");onEdit:v=>cmd("attack",v);enabled:sel.length>0}
    Rail{x:278;y:477;width:221;label:"Release";tone:gold;value:val("release");onEdit:v=>cmd("release",v);enabled:sel.length>0}
    Rail{x:536;y:477;width:223;label:"Pulse rise";tone:gold;value:s.riseMs||0;limit:200;suffix:" ms";onEdit:v=>cmd("riseMs",v)}
    }
    Item{visible:screen===1&&tab===3;anchors.fill:parent
     Btn{x:20;y:10;width:164;height:42;label:"Fixture mixer";onGo:tab=2}
     
    Cap{x:20;y:78;text:s.midi?"X-TOUCH    /    CONNECTED":"X-TOUCH    /    OFFLINE";color:s.midi?mint:dim}
    Row{x:20;y:106;spacing:8
     Repeater{model:deck.banks;Btn{width:86;fs:13;label:modelData;on:s.bank===index;onGo:cmd("bank",index)}}
    }
    Cap{x:20;y:176;text:"PLAYBACKS    /    RECALL AND TRIM"}
    Repeater{model:8
     Item{x:20+378*(index%2);y:208+61*Math.floor(index/2)
      Btn{width:140;label:s.slots?["Atmosphere","Vocal","Breakdown","Build","Drop","Peak","Cinema","Techno","House","Festival","Minimal","Outro"][s.slots[index]]:"";on:s.slot===index;enabled:sel.length>0&&!s.show;onGo:cmd("slot",index)}
      Rail{x:159;width:190;label:"Level";value:s.play?s.play[index]:0;onEdit:v=>cmd("play",[index,v])}
     }
    }
    Cap{x:20;y:461;text:"COLOR PAIRS    /    A + B";color:mint}
    Row{x:20;y:488;spacing:6
     Repeater{model:["Ice","Sunset","Lagoon","Neon","Flame","Halo","UV","Jade"]
      Btn{width:88;label:modelData;enabled:sel.length>0
       property var pair:[[3,2],[4,1],[7,3],[6,2],[1,4],[0,4],[5,6],[3,7]][index]
       on:!!s.colors&&sel.every(l=>l.blend>=2)&&same("a",s.colors[pair[0]])&&same("b",s.colors[pair[1]])
       onGo:{cmd("pair",index);cmd("blend",2)}
       Rectangle{x:8;y:37;width:36;height:4;color:s.colors?"#"+s.colors[parent.pair[0]]:ink}
       Rectangle{x:44;y:37;width:36;height:4;color:s.colors?"#"+s.colors[parent.pair[1]]:ink}
      }}
    }
    }
   }
   Rectangle{anchors.fill:parent;color:surface;visible:laserEditor
    MouseArea{anchors.fill:parent}
    Rectangle {
     id:operatorPanel
     objectName:"wookieOperator"
     // Only a local operator can copy values to/from this session's cue book.
     // Never derive projector DMX from moving-head angles or network presets.
     property var cueBook:({})
     readonly property string positionKey:heads.length?JSON.stringify([s.mask&15,heads.map(h=>[h.aim,h.xy,h.spread])]):""
     readonly property bool hasPosition:!!positionKey && !!cueBook[positionKey]
     property string notice:""
     readonly property bool hasDefault:!!s.wookieDefault && s.wookieDefault.length===7
     readonly property bool draftDefault:hasDefault && s.wookieDefault[5]==null
     property bool saving:false
     function saveDefault(){
      if(armed||sending||saving||!online)return
      const v=settings()
      if(v.length!==7){notice="Fill all seven fields first";return}
      saving=true
      notice="Saving default…"
      saveTimeout.restart()
      deck.cmd("saveWookieDefault",v)
     }
     Timer{id:saveTimeout;interval:4000;onTriggered:{operatorPanel.saving=false;operatorPanel.notice="Save unconfirmed"}}
     Connections{
      target:s
      function onWookieSaveChanged(){
       if(!operatorPanel.saving)return
       saveTimeout.stop()
       operatorPanel.saving=false
       operatorPanel.notice=s.wookieSave>0?"Default saved locally":"Save failed"
      }
     }
     function loadDefault(){
      if(armed||sending||saving||!hasDefault)return
      values=[]
      for(let i=0;i<7;i++)parameters.itemAt(i).entry.text=s.wookieDefault[i]==null?"":String(s.wookieDefault[i])
      notice=draftDefault?"Starter cue · verify all fields and supply X and Y":"Loaded · verify all values"
     }
     function storePosition(){
      const v=settings()
      if(!positionKey||v.length!==7||armed){notice="Select heads and fill all seven fields";return}
      let next=Object.assign({},cueBook)
      next[positionKey]=v.slice()
      cueBook=next
      notice="Saved for this position"
     }
     function loadPosition(){
      if(!hasPosition||armed)return
      const v=cueBook[positionKey]
      for(let i=0;i<7;i++)parameters.itemAt(i).entry.text=String(v[i])
      notice="Loaded · verify before arming"
     }
     onPositionKeyChanged:{
      disarm()
      notice=""
      if(parameters && parameters.count===7)
       for(let i=0;i<7;i++)if(parameters.itemAt(i))parameters.itemAt(i).entry.text=""
     }
     anchors.fill:parent
     visible:route.usb
     color:surface
     z:10
     property bool armed:false
     property bool sending:false
     property var values:[]
     readonly property bool ready:visible && deck.online && !!s.live && !s.black && !s.show &&
         !s.strobing && s.gm>0 && route.status==="Streaming" && !route.pending &&
         Qt.application.state===Qt.ApplicationActive && !!route.hardware && !visuals && !outputMenu
     function disarm(){
      if(sending && route.hardware)route.hardware.localCue(0,[])
      sending=false
      armed=false
     }
     function settings(){
      let v=[]
      for(let i=0;i<7;i++){
       let field=parameters.itemAt(i).entry
       if(!field.acceptableInput)return []
       v.push(Number(field.text))
      }
      return v
     }
     onReadyChanged:if(!ready)disarm()
     onVisibleChanged:if(!visible)disarm()
     Component.onDestruction:disarm()
     Bar{title:"Wookie 200R   /   d301   /   9 CH"}
     Btn{x:711;y:5;width:106;height:33;label:"Back";onGo:{operatorPanel.disarm();laserEditor=false}}
     Txt{x:24;y:68;width:765;height:75;wrapMode:Text.WordWrap;font.pixelSize:19;color:paper
      text:"Qualified operator only. Confirm the beam stop, exclusion zone and emergency interlock. Use only a verified cue. No audience scanning. DMX does not control laser power."}
     Row{x:24;y:165;spacing:9
      Repeater{id:parameters;model:["Pattern","Size","Roll X","Roll Y","Roll Z","X","Y"]
       Item{width:102;height:92
        property alias entry:input
        Cap{text:modelData}
        Rectangle{y:28;width:102;height:52;color:field;border.color:input.activeFocus?mint:rule
         TextInput{id:input;objectName:"cueField"+index;anchors.fill:parent;horizontalAlignment:TextInput.AlignHCenter;verticalAlignment:TextInput.AlignVCenter
          color:paper;font.pixelSize:22;readOnly:operatorPanel.armed;selectByMouse:true
          validator:IntValidator{bottom:index<2?1:0;top:index===0?13:127}
         }
        }
       }
      }
     }
     Txt{x:24;y:248;width:770;height:27;color:dim;font.pixelSize:15
      text:"Pattern 1–13   ·   Size 1–127   ·   Rotation and position 0–127   ·   Position cues last this session"}
     Btn{x:24;y:280;width:207;height:40;fs:15;label:"Save for position";enabled:!!operatorPanel.positionKey&&!operatorPanel.armed;onGo:operatorPanel.storePosition()}
     Btn{x:240;y:280;width:175;height:40;fs:15;label:"Load cue";enabled:operatorPanel.hasPosition&&!operatorPanel.armed;onGo:operatorPanel.loadPosition()}
     Btn{x:425;y:280;width:177;height:40;fs:15;label:operatorPanel.hasDefault&&!operatorPanel.draftDefault?"Replace default":"Save default";enabled:online&&!operatorPanel.armed&&!operatorPanel.saving;onGo:operatorPanel.saveDefault()}
     Btn{x:612;y:280;width:180;height:40;fs:15;label:"Load default";enabled:operatorPanel.hasDefault&&!operatorPanel.armed&&!operatorPanel.saving;onGo:operatorPanel.loadDefault()}
     Txt{x:24;y:414;width:768;height:28;color:mint;verticalAlignment:Text.AlignVCenter;font.pixelSize:15
      text:operatorPanel.notice||(!operatorPanel.positionKey?"Select moving heads to link a cue":operatorPanel.hasPosition?"Position cue available":"No cue for this position")}
     Btn{x:24;y:332;width:295;height:78;label:operatorPanel.armed?"Disarm":"Verify and arm";enabled:operatorPanel.ready&&!operatorPanel.saving
      onGo:{
       if(operatorPanel.armed){operatorPanel.disarm();return}
       operatorPanel.values=operatorPanel.settings()
       operatorPanel.armed=operatorPanel.values.length===7
      }}
     Rectangle{x:337;y:332;width:455;height:78;color:operatorPanel.sending?rose:operatorPanel.armed?gold:field
      Txt{anchors.centerIn:parent;color:operatorPanel.armed?ink:dim;text:operatorPanel.sending?"DMX CUE ACTIVE   /   RELEASE TO STOP":"Hold for supervised test   ·   2 s max"}
      MouseArea{id:deadman;anchors.fill:parent;enabled:operatorPanel.ready&&operatorPanel.armed
       onPressed:{
        operatorPanel.sending=route.hardware.localCue(1,operatorPanel.values)
        if(!operatorPanel.sending)operatorPanel.disarm()
       }
       onReleased:operatorPanel.disarm()
       onCanceled:operatorPanel.disarm()
       onExited:if(pressed)operatorPanel.disarm()
      }
     }
     Timer{running:operatorPanel.sending;repeat:true;interval:50
      onTriggered:if(!operatorPanel.ready||!deadman.pressed||!route.hardware.localCue(2,operatorPanel.values))operatorPanel.disarm()}
     Timer{running:operatorPanel.armed;interval:10000;onTriggered:operatorPanel.disarm()}
     Txt{x:24;y:445;width:762;height:65;wrapMode:Text.WordWrap;font.pixelSize:17;color:operatorPanel.sending?rose:dim
      text:!operatorPanel.ready?"Requires Live, streaming Micro, positive master, no blackout, no show and no strobe.":operatorPanel.armed?"Armed for one hold. Release and use the physical interlock to stop.":"Disarmed. Enter all seven operator-approved parameters before arming."}
    }

    Bar{title:"Wookie 200 R   /   Laser FX"}
    Num{x:324;y:12;color:dim;text:"CAPTURE PREVIEW   ·   RED";font.pixelSize:14}
    Btn{x:711;y:5;width:106;height:33;label:"Back";onGo:laserEditor=false}
    Item{x:20;y:54;width:788;height:520
     Rectangle{width:412;height:154;color:field;clip:true
      Repeater{model:7
       Rectangle{
        property var beam:s.laserRays&&s.laserRays[index]?s.laserRays[index]:[0,0,0]
        property real dx:beam[0]*137
        property real dy:95+beam[1]*40
        x:205;y:142-height;width:2;height:Math.sqrt(dx*dx+dy*dy)
        transformOrigin:Item.Bottom;rotation:Math.atan2(dx,dy)*180/Math.PI
        color:"#ff374b";opacity:Math.min(1,Math.sqrt(beam[2]/150))
       }
      }
      Line{y:142;width:412}
      Num{x:12;y:8;font.pixelSize:13;color:s.laserOn?rose:dim;text:s.laserOn?"OUTPUT":"DARK"}
      Num{x:112;y:8;width:288;horizontalAlignment:Text.AlignRight;font.pixelSize:14;color:paper;text:laserStatus}
      Txt{anchors.centerIn:parent;visible:!s.laserOn;text:!laserReady?laserStatus:s.laserMode===0?"Laser off":s.laserMode===1&&s.laserSource<0?"Waiting for an AutoLoop":s.laserLevel===0?"Level at zero":"Rest";color:dim}
     }
     Row{x:429;spacing:4
      Repeater{model:["Off","AutoLoops","Manual"]
       Btn{width:[74,141,136][index];height:39;label:modelData;accent:index===1?mint:rose;enabled:!route.usb&&(index!==2||laserReady);on:s.laserMode===index;onGo:cmd("laserMode",index)}
      }
     }
     Txt{x:430;y:50;width:357;height:50;wrapMode:Text.WordWrap;font.pixelSize:15;color:dim
      text:!laserReady?laserStatus+"  ·  Preview needs live output.":s.laserMode===1?"Follows the most recent active loop. Choose a shape below to take over.":s.laserMode===2?"Manual overrides the loop. Press AutoLoops to rejoin the current phrase.":"Choose a shape to start or AutoLoops to follow the lighting score."}
     Btn{x:430;y:112;width:357;height:42;label:s.laserSource>=0&&s.loopNames?"Following  ·  "+s.loopNames[s.laserSource]+"    ›":"Open AutoLoops    ›";onGo:navigate(9,true)}
     Cap{y:173;text:"MANUAL EFFECTS"}
     Num{x:300;y:172;width:488;horizontalAlignment:Text.AlignRight;font.pixelSize:14;color:dim;text:"Select a shape to play"}
     Repeater{model:s.laserNames||[]
      Btn{id:shapePad;x:132*(index%6);y:200+84*Math.floor(index/6);width:128;height:80
       property int kind:index
       enabled:laserReady;on:s.laserCue===index;accent:rose
       onGo:cmd("laserPattern",index);Accessible.name:modelData
       Repeater{model:7
        Rectangle{
         property int j:index-3
         property int k:shapePad.kind
         property real dx:j*[10,6,9,10,7,10,10,10,10,11,9,10][k]+(k===4?15:0)
         property real dy:30+(k===2?10*Math.sin(j):k===3?(index%2?7:-9):k===7?8-j*j*2:k===8?j*4:k===10?8:0)
         x:63;y:43-height;width:1.75;height:Math.sqrt(dx*dx+dy*dy)
         transformOrigin:Item.Bottom;rotation:Math.atan2(dx,dy)*180/Math.PI
         color:shapePad.on?ink:rose;opacity:k===5?(index+1)/7:k===6?1-.23*Math.abs(j):k===9&&j>0? 0.16:k===11&&j!==2? 0.24:k===3&&index%2? 0.35:.9
        }
       }
       Txt{anchors.horizontalCenter:parent.horizontalCenter;y:51;text:modelData;color:shapePad.on||shapePad.pressed?ink:paper;font.pixelSize:15}
      }
     }
     Rail{x:3;y:387;width:367;label:"Laser level";tone:rose;value:s.laserLevel||0;onEdit:v=>cmd("laserLevel",v)}
     Rail{x:405;y:387;width:379;label:"Fan width";tone:rose;value:s.laserWidth||0;onEdit:v=>cmd("laserWidth",v)}
     Cap{y:450;text:s.laserMode===1?"LOOP SPEED":"MANUAL SPEED   /   RELATIVE TO FX"}
     Row{y:477;spacing:4
      Repeater{model:5
       Btn{width:116;height:40;label:rates[index];accent:gold;on:(s.laserMode===1?s.loopRate:s.laserSpeed)===index
        onGo:cmd(s.laserMode===1?"loopRate":"laserSpeed",index)}
      }
      Btn{width:188;height:40;label:"Reverse laser";on:!!s.laserReverse;onGo:cmd("laserReverse",on?0:1)}
     }
    }
   }
  }
  Rectangle{visible:!visuals;x:1144;y:118;width:333;height:588;color:surface
   Bar{title:s.show?"Playback":"Active layers";detail:s.show?"Timecode":sel.length===8?"All fixtures":sel.length+" selected"}
   Item{visible:!!s.show;x:17;y:55;width:299;height:224
    readonly property int total:s.show===61?212427:195140
    readonly property int ms:s.showMs||0
    function stamp(t){let n=Math.floor(Math.max(0,t)/1000);return Math.floor(n/60)+":"+("0"+n%60).slice(-2)}
    Cap{text:s.black?"BLACKOUT   /   CLOCK RUNNING":"QLC+   /   TIMECODE";color:s.black?rose:mint}
    Txt{y:26;font.pixelSize:21;text:song}
    Num{y:67;font.pixelSize:26;text:parent.stamp(parent.ms);color:mint}
    Num{y:75;anchors.right:parent.right;text:"−"+parent.stamp(parent.total-parent.ms);color:dim}
    Rectangle{y:111;height:5;width:299;color:rule
     Rectangle{height:5;width:299*Math.min(1,parent.parent.ms/parent.parent.total);color:mint}}
    Num{y:134;text:(s.show===61?"90":"155")+" BPM    /    "+(route.usb?"Micro":"Art-Net");color:dim}
    Btn{y:177;width:145;label:"Take live";onGo:cmd("live")}
    Btn{x:151;y:177;width:148;label:"Stop show";fg:rose;onGo:cmd("stop")}
   }
   Repeater{model:s.show?[]:["AutoLoops","Queue","Position","Movement","Rhythm","Color"]
    Rectangle{id:layer;x:0;y:44+42*index;width:333;height:41
     property var chosen:s.lanes?s.lanes.map((v,i)=>i).filter(i=>(s.mask&(1<<i))&&(index===2||index===3?i<4:true)):[]
     property int dest:[9,9,3,4,5,2][index]
     property string detail:!chosen.length?"—":index===0?loopString(chosen.map(i=>s.loops?s.loops[i]:-1)):index===1?loopString(chosen.map(i=>s.queued?s.queued[i]:-1)):
       describe(chosen.map(i=>{let l=s.lanes[i],auto=running(i)
        if(index===2)return auto&&s.loopAim&&Object.keys(s.loopAim[i]).length?"Override":auto&&s.activeAim?forms[s.activeAim[i]]:l.xy?"XY":forms[l.aim]
        if(index===3)return s.frozen?"Frozen":moves[auto&&s.activeMotion?s.activeMotion[i]:l.motion]
        if(index===4)return s.pulse&(1<<i)?"Roll "+pulseTime:auto?"Loop":beats[l.beat]
        return auto&&s.loopPaint?["Artist","A / B","Solid A","Solid B"][s.loopPaint[i]]:["Solid A","Solid B","Pairs","Wave","Drift"][l.blend]
       }))
     color:layerTouch.containsMouse?keyBg:"#25272a"
     Glyph{x:13;y:12;width:16;name:index===1?"timer":pageIcons[layer.dest]}
     Txt{x:39;height:41;text:modelData;color:dim;font.pixelSize:14}
     Txt{x:128;width:166;height:41;text:layer.detail;elide:Text.ElideRight;horizontalAlignment:Text.AlignRight;font.pixelSize:14;color:layer.detail==="—"?dim:index===1?gold:index===0?mint:paper}
     Glyph{x:304;y:14;width:14;name:"chevron-right";opacity:.5}
     MouseArea{id:layerTouch;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onPressed:navigate(layer.dest,true)}
    }
   }
   Item{y:301;width:333;height:287
    Bar{title:["Output trims","Group masters","Output color","Live coordinates","Movement","Pulse roll","Timecode","Clock","Scene control","Loop playback"][screen]}
    Item{x:17;y:58;width:299;height:213
     visible:screen===0||screen===1
     Repeater{model:["Spot master","PAR master",screen===0?"Loop energy":"Accent strength"]
      Rail{y:index*56;label:modelData;width:299;value:index<2?(s.trim?s.trim[index]:0):screen===0?s.loopEnergy||0:s.hit||0;onEdit:v=>index<2?cmd("trim",[index,v]):cmd(screen===0?"loopEnergy":"hit",v)}}
     Btn{y:169;width:145;label:"Freeze";on:!!s.frozen;onGo:cmd("freeze")}
     Btn{x:150;y:169;width:149;label:looping?"Stop loops":"AutoLoops";onGo:looping?cmd("loopStop"):navigate(9,true)}
    }
    Item{x:17;y:53;visible:screen===3
     Repeater{model:4
      Item{y:44*index;width:299;height:40
       Num{x:0;height:40;text:lamp(index);color:(s.mask>>index)&1?mint:dim}
       Num{x:54;height:40;text:"P "+(s.positions?s.positions[index][0].toFixed(1):"—")+"°"}
       Num{x:184;height:40;text:"T "+(s.positions?s.positions[index][1].toFixed(1):"—")+"°"}
      }}
     Btn{y:182;width:299;height:38;label:"Freeze motion";on:!!s.frozen;onGo:cmd("freeze")}
    }
    Item{x:17;y:57;visible:screen===2
     Repeater{model:8
      Item{x:154*Math.floor(index/4);y:54*(index%4)
       Rectangle{width:24;height:35;color:hue(index)}
       Num{x:34;y:0;font.pixelSize:13;color:dim;text:lamp(index)}
       Num{x:34;y:17;text:s.outputRGB?"#"+s.outputRGB[index].toUpperCase():"—"}
      }}
    }
    Item{x:17;y:57;visible:screen===7
     Repeater{model:["Native tempo","Pulse interval","Pulse target","Audio follow"]
      Item{y:index*40
       Txt{color:dim;text:modelData;font.pixelSize:15}
       Num{x:135;width:162;horizontalAlignment:Text.AlignRight;text:[s.qlcBpm+" BPM",s.pulse?s.interval+" ms":"Off",s.pulse?s.pulse.toString(2).split("1").length-1+" fixtures":"—",s.follow?s.audioEnabled?s.audioState:"QLC+":"Manual"][index]}
      }}
     Btn{y:170;width:299;height:43;label:"Follow QLC+";on:!!s.follow;onGo:cmd("follow",1)}
    }
    Item{x:17;y:58;visible:[4,5].includes(screen);width:299
     property var fields:screen===4?["travel","phase","transition"]:screen===5?["pulseDepth","riseMs","depth"]:["attack","release","riseMs"]
     property var captions:screen===4?["Travel","Phase","Transition"]:screen===5?["Pulse depth","Pulse rise","Rhythm depth"]:["Attack","Release","Pulse rise"]
     Repeater{model:3
      Rail{y:index*56;width:299;property string param:parent.fields[index];label:parent.captions[index];minimum:param==="transition"?100:0
       limit:param==="riseMs"?200:param==="transition"?1800:param==="crate"?6:100
       suffix:limit>100?" ms":param==="crate"?"":"%";enabled:param==="riseMs"||param==="pulseDepth"||(screen===3||screen===4?heads.length>0:sel.length>0)
       value:param==="riseMs"||param==="pulseDepth"?s[param]||0:val(param);onEdit:v=>cmd(param,v)}
     }
     Btn{y:169;width:299;label:screen===4?"Positions & optics   ›":"End roll";enabled:screen===4||!!s.pulse;onGo:screen===4?navigate(3,true):cmd("endPulse")}
    }
    Item{x:17;y:56;visible:screen===9
     Cap{text:"LAUNCH"}
     Num{x:85;width:214;height:18;font.pixelSize:13;horizontalAlignment:Text.AlignRight;elide:Text.ElideRight;color:queuedAny?gold:dim;text:queuedAny?"Queued   "+loopString(s.queued):["Now","Beat","Bar"][s.loopQuant||0]}
     Choices{y:24;span:299;field:"loopQuant";items:["Now","Beat","Bar"]}
     Row{y:79;spacing:4
      Btn{width:147;label:"Latch";on:s.loopMode===0;onGo:cmd("loopMode",0)}
      Btn{width:148;label:"Hold";on:s.loopMode===1;onGo:cmd("loopMode",1)}
     }
     Btn{y:140;width:299;height:35;label:"Release selected";onGo:cmd("loopOff")}
     Btn{y:181;width:299;height:35;label:"Stop all loops";fg:rose;onGo:cmd("loopStop")}
    }
    Item{x:17;y:61;visible:screen===6||screen===8
     Cap{text:s.show?"PLAYING":"PLAYBACK"}
     Txt{y:26;font.pixelSize:20;text:s.show?song:s.recall>=0?s.names[s.recall]:"Ready"}
     Btn{y:78;width:299;label:screen===8?"Scene memories":"Performance presets";onGo:navigate(screen===8?6:8,true)}
     Btn{y:133;width:299;label:"Undo scene recall";enabled:!!s.previous;onGo:cmd("undo")}
    }
   }
  }
  Loader{x:0;y:118;width:1477;height:588;visible:visuals;source:"Visuals.qml"
   onStatusChanged:if(status===Loader.Error)visuals=false
   onLoaded:{item.token=deck.token;item.desk=s;item.control=deck.cmd;item.poll()}
  }
  Rectangle{x:1480;y:118;width:120;height:588;color:surface
   Bar{title:"Master"}
   Fader{x:12;y:58;height:450;main:true;value:s.gm||0;level:s.meters?Math.max(...s.meters):0;onEdit:v=>cmd("gm",v)}
   Row{x:9;y:530;spacing:4
    Repeater{model:[-1,1];Btn{width:49;height:40;fs:19;label:index?"+":"−";onGo:cmd("gm",Math.min(100,Math.max(0,s.gm+modelData)))}}
   }
  }
  Rectangle{y:709;width:1600;height:131;color:"#25272a"
   Dial{x:2;y:16;title:"ACCENT";param:"hit"}
   Btn{x:118;y:17;width:94;height:97;label:"Hold";glyph:"sun";enabled:canAccent&&sel.length>0;on:!!s.held&&s.held.includes(8);hold:true;onGo:cmd("flash",[8,1]);onUp:cmd("flash",[8,0])}
   Btn{x:216;y:17;width:86;height:97;label:"Hit";glyph:"activity";enabled:canAccent&&sel.length>0;on:!!s.held&&s.held.includes(9);onGo:cmd("flash",[9,1])}
   Line{x:316;y:13;width:1;height:105}
   Dial{x:322;y:16;title:"STROBE Hz";param:"strobeRate";raw:s.hz||0;low:1;high:20;suffix:" Hz";tone:rose}
   Dial{x:427;y:16;title:"STROBE DEPTH";param:"strobeDepth";tone:rose}
   Btn{x:545;y:17;width:134;height:97;glyph:"zap";label:s.locked?"Locked":s.strobing?"Holding":s.show?"Show active":s.black?"Blackout":s.wallReady&&(!s.live||!s.mask)?"Wall strobe":!s.live?"Go live first":!s.mask?"Select lights":"Strobe";on:!!s.strobing;accent:rose;fg:rose;enabled:!!s.strobing||!!((s.live&&s.mask||s.wallReady)&&!s.black&&!s.show&&s.preview);smart:true;hold:true;onGo:{began=Date.now();cmd("smartGate",["ui",1])}onUp:cmd("smartGate",["ui",Date.now()-began>=350?-1:0])}
   Txt{x:522;y:113;width:177;horizontalAlignment:Text.AlignHCenter;visible:route.usb;color:rose;font.pixelSize:11;text:"Includes white FX5 LEDs"}
   Line{x:694;y:13;width:1;height:105}
   Dial{x:709;y:16;title:"PULSE DEPTH";param:"pulseDepth";tone:gold}
   Btn{x:835;y:17;width:182;height:97;label:s.pulse?"Tap pulse   "+pulseTime:"Tap pulse";glyph:"audio-waveform";accent:gold;fg:gold;enabled:sel.length>0&&!s.show;tempoKey:true;pulseKey:true;onGo:strike("pulseTap")
    Rectangle{anchors.bottom:parent.bottom;height:4;width:s.pulse?parent.width*(1-s.pulsePhase):0;color:gold}
    Rectangle{anchors.fill:parent;color:gold;opacity:s.pulse? 0.24*s.pulseGlow:0}
   }
   Btn{x:1022;y:17;width:115;height:97;label:"Slower  ½";glyph:"chevrons-left";enabled:!!s.pulse&&s.division> -2;onGo:cmd("shorten",-1)}
   Btn{x:1142;y:17;width:115;height:97;label:"Faster  2×";glyph:"chevrons-right";enabled:!!s.pulse&&s.division<3;onGo:cmd("shorten",1)}
   Btn{x:1262;y:17;width:115;height:97;label:"End roll";glyph:"circle-stop";enabled:!!s.pulse;onGo:cmd("endPulse")}
   Btn{x:1394;y:17;width:191;height:97;label:"DROP";glyph:"arrow-down-to-line";fs:19;accent:gold;base:"#59442a";fg:gold;enabled:!s.show&&(!!s.pulse||sel.length>0);onGo:cmd("drop")}
  }
  Timer{id:resetTimer;interval:2200}
  Rectangle{
   x:1143;y:117;width:446;height:205;z:300;visible:outputMenu;color:"#202327";border.color:"#52575d"
   MouseArea{anchors.fill:parent}
   Cap{x:16;y:14;text:"DMX OUTPUT    /    UNIVERSE 1"}
   Btn{x:395;y:7;width:39;height:29;label:"\u00d7";fs:20;base:field;onGo:outputMenu=false}
   Btn{x:16;y:47;width:183;height:46;label:"Art-Net";on:route.active==="Art-Net";accent:lilac
    enabled:!route.pending&&(on||route.available("Art-Net"));onGo:if(!on)route.selectOutput("Art-Net")}
   Btn{x:206;y:47;width:224;height:46;label:route.usb&&route.status==="Fault"?"Retry USB":"SoundSwitch Micro";on:route.usb;accent:gold
    enabled:!route.pending&&(on?route.status==="Fault"&&!!s.black&&!s.live&&!s.show:!!(s.patchReady&&s.black&&!s.show&&!s.live&&route.available("Micro")));onGo:{
     if(!on)route.selectOutput("Micro")
     else if(route.status==="Fault"&&s.black&&!s.live&&!s.show)route.hardware.retryMicro()
    }}
   Txt{x:17;y:100;text:"127.0.0.1   /   Net 0   U 0";font.pixelSize:14;color:dim}
   Txt{x:207;y:100;text:"USB    /    "+route.status;font.pixelSize:14;color:route.ready||route.status==="Streaming"?mint:route.usb?rose:dim}
   Line{x:16;y:130;width:414;height:1}
   Txt{x:16;y:140;width:414;height:54;wrapMode:Text.WordWrap;font.pixelSize:15;color:route.error?rose:dim
    text:route.error||(!s.patchReady?"Micro unavailable. Check Live/physical.json and restart.":!route.active?"Check the Universe 1 patch in QLC+.":route.usb?
     route.status==="Streaming"?"USB writer active. Check the rig visually. Wookie is manual only. Check the interlock.":"On fault, Stop All, engage blackout, reconnect and press Retry USB.":
     route.ready?"Press Stop All and engage blackout before selecting Micro. Check the physical patch.":
     route.status==="Multiple devices"?"Connect only the Micro you want to use.":route.status==="Plugin missing"?"SoundSwitch Hardware is unavailable. Check the installation.":"Plug in a SoundSwitch Micro. It appears automatically. Art-Net stays active until you switch.")
   }
  }
 }


 Rectangle{anchors.fill:parent;color:"#ec0a0d14";visible:!online
  MouseArea{anchors.fill:parent}
  Txt{anchors.centerIn:parent;text:"Waiting for the live engine…";font.pixelSize:26}
  Btn{anchors.centerIn:parent;anchors.verticalCenterOffset:78;width:300;label:"Stop and clear output";base:"#78283a";fg:"white";onGo:{
   emergencyStop()
   fallback=true
  }}
  Btn{anchors.centerIn:parent;anchors.verticalCenterOffset:146;width:300;label:"Show native emergency controls";onGo:fallback=true}
 }
}



