import QtQuick
import WallVideo 1.0
Rectangle {
 id:v
 color:"#111315"
 property string token:""
 property var desk:null
 property var control
 readonly property var c:cfg
 QtObject{
  id:cfg
  property var enabled
  property var black
  property var auto
  property var hold
  property var freeze
  property var live
  property var cue
  property var transition
  property var duration
  property var master
  property var ceiling
  property var overall
  property var speed
  property var contrast
  property var complexity
  property var scale
  property var rotation
  property var camera
  property var sync
  property var follow
  property var tint
  property var direction
  property var regionL
  property var regionR
  property var primary
  property var secondary
  property var sensitivity
  property var bass
  property var high
  property var beat
  property var residence
  property var bias
  property var style
  property var echo
  property var delay
  property var device
  property var endpoint
  property var pair
  property var gain
  property var buffer
  property var norm
  property var quality
  property var display
  property var mode
  property var width
  property var height
  property var left
  property var top
  property var fit
  property var cropX
  property var cropY
  property var flipX
  property var flipY
  property var turn
  property var safe
  property var pattern
  property var headline
  property var edition
  property var linkLoops
  property var bindings
  property var spout
  property var fav
  property var mapping
 }
 property int known:-1
 property int edits:0
 property int ack:0
 property bool primed:false
 property var stats:({})
 property var audio:({})
 property var devices:[]
 property var names:[]
 property var levels:[]
 property var history:[]
 property var trans:[]
 property int pending:-1
 property int queued:-1
 property int loopIndex:0
 property var defaults:[]
 readonly property int mapped:cfg.bindings&&cfg.bindings[loopIndex]>=0?cfg.bindings[loopIndex]:-1
 property int tab:0
 property int filter:0
 property int energy:0
 property string mapName:"pulse"
 property var ops:[]
 property bool busy:false
 property double sent:0
 property var request

 
 property string endpoint:"http://127.0.0.1:18495/"+token
 readonly property color ink:"#121417"
 readonly property color panel:"#232529"
 readonly property color line:"#3b3e43"
 readonly property color quiet:"#acb3bc"
 readonly property color paper:"#edf0f3"
 readonly property color mint:"#63d5b6"
 readonly property color gold:"#edb75c"
 readonly property color red:"#ff7786"
 readonly property color blue:"#90bbdf"
 readonly property bool ready:primed&&desk!==null
 readonly property bool linked:stats.fps!==undefined
 readonly property var banks:["Show","Spaces","Matter","Orbit","Archive","★","Recent"]
 readonly property var labels:["Energy","Ambient","Low","Medium","High","Peak"]
 readonly property var groupMasks:[255,15,112,51,76,6,9,85,170,128,240,204,102,153]
 readonly property var groupNames:["All","Spots","PARs","Left","Right","Inner","Outer","Odd","Even","FX only","PARs + FX","Right + FX","Mid strips","Edge strips"]
 readonly property var starred:c.fav||[]
 readonly property var choices:ready?(filter===6?history:names.map((n,i)=>i)).filter(i=>{
  let f=i<23?4:[23,28,30,32].includes(i)?1:[25,27,29].includes(i)?2:3
  return ((filter===0&&i>=23)||filter===6||filter===f||(filter===5&&starred.includes(i)))&&(!energy||(energy>=levels[i][0]&&energy<=levels[i][1]))&&names[i].toLowerCase().includes(search.text.toLowerCase())
 }):[]
 function edit(k,x,drag=false){
  if(drag&&k!=="map")ops=ops.filter(a=>a[0]!==k)
  if(k==="map")ops=ops.filter(a=>a[0]!=="map"||a[1][0]!==x[0]||a[1][1]!==x[1])
  ops.push([k,x]);edits++
  if(drag){if(!flush.running)flush.start()}else poll()
 }
 Timer{id:flush;interval:16;onTriggered:v.poll()}
 function poll(){
  if(!token||(!visible&&!ops.length))return
  if(busy&&Date.now()-sent<1100)return
  let sequence=edits
  let r=new XMLHttpRequest()
  request=r;busy=true;sent=Date.now()
  r.open("POST",endpoint)
  r.onreadystatechange=function(){
   if(r.readyState!==4||r!==request)return
   busy=false
   if(r.status===200){
    let u=JSON.parse(r.responseText)
    if(u.known!==undefined){
     if(!names.length){levels=u.levels;trans=u.trans;names=u.names}
     devices=u.devices;defaults=u.defaults;known=u.known
    }
    for(let k in u.c){
     let next=u.c[k]
     if(typeof next==="object"?JSON.stringify(cfg[k])!==JSON.stringify(next):cfg[k]!==next)cfg[k]=next
    }
    if(JSON.stringify(history)!==JSON.stringify(u.history))history=u.history
    pending=u.pending;queued=u.queued
    if(!sequence||sequence===ack||Date.now()-lastStats>80){
     stats=u.stats;audio=u.audio;lastStats=Date.now()
     if(audio.wave||hadWave)scope.requestPaint()
     hadWave=!!audio.wave
    }
    ack=sequence;primed=true
   }
   if(ops.length&&!flush.running)poll()
  }
  r.send(JSON.stringify({wall:ops.splice(0),known:known,compact:true}))
 }
 property double lastStats:0
 property bool hadWave:false
 Timer{interval:100;repeat:true;running:visible;onTriggered:v.poll()}
 onVisibleChanged:if(token)poll()
 MouseArea{anchors.fill:parent}
 component T: Text{
  color:v.paper;font.family:"Segoe UI";font.pixelSize:15;font.weight:Font.DemiBold
  elide:Text.ElideRight;verticalAlignment:Text.AlignVCenter
 }
 component N:T{font.family:"Consolas";font.weight:Font.Normal;color:v.quiet;font.pixelSize:14}
 component B:Rectangle{
  id:b;property string label:"";property color tone:v.mint;property bool lit:false;property int fs:14
  signal go()
  width:82;height:34;radius:2;opacity:enabled?1:.44
  activeFocusOnTab:visible&&enabled
  Accessible.role:Accessible.Button
  Accessible.name:label
  border.width:activeFocus?2:0
  border.color:v.paper
  Keys.onSpacePressed:event=>{if(!event.isAutoRepeat)go()}
  Keys.onReturnPressed:event=>{if(!event.isAutoRepeat)go()}
  color:lit||hit.pressed?tone:hit.containsMouse?"#484d54":"#34373c"
  T{anchors.fill:parent;anchors.margins:3;text:b.label;color:b.lit||hit.pressed?v.ink:b.tone===v.mint?v.paper:b.tone;font.pixelSize:b.fs;horizontalAlignment:Text.AlignHCenter;fontSizeMode:Text.HorizontalFit;minimumPixelSize:11}
  MouseArea{id:hit;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onPressed:b.go()}
 }
 component F:Item{
  id:f;property string key;property string label;property string unit:"%";property real lo:0;property real hi:100
  property int val:Number(v.c[key]||0);property int temp:0
  property int submitted:0;property int shown:slide.pressed||submitted>v.ack?temp:val
  property var apply:function(n){v.edit(f.key,n,true)}
  width:200;height:43
  Accessible.role:Accessible.Slider
  Accessible.name:label
  activeFocusOnTab:visible&&enabled
  Keys.onLeftPressed:slide.set(shown-1)
  Keys.onRightPressed:slide.set(shown+1)
  Rectangle{anchors.fill:parent;visible:f.activeFocus;color:"transparent";border.color:v.quiet}
  T{height:20;text:f.label;color:v.quiet;font.pixelSize:14}
  N{height:20;width:parent.width;horizontalAlignment:Text.AlignRight;text:f.shown+f.unit;color:v.paper}
  Rectangle{y:28;width:parent.width;height:5;color:v.ink
   Rectangle{width:parent.width*(f.shown-f.lo)/(f.hi-f.lo);height:5;color:v.mint
    Rectangle{x:parent.width-2;y:-4;width:4;height:13;color:v.paper}
   }
  }
  MouseArea{id:slide;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.SizeHorCursor
   function set(n){
    let z=Math.max(f.lo,Math.min(f.hi,Math.round(n)))
    if(z===f.temp&&f.submitted>v.ack)return
    f.temp=z;f.apply(z);f.submitted=v.edits
   }
   onReleased:if(v.ops.length)v.poll()
   onPressed:m=>set(f.lo+(f.hi-f.lo)*m.x/width)
   onPositionChanged:m=>{if(pressed)set(f.lo+(f.hi-f.lo)*m.x/width)}
   onWheel:w=>{set(f.shown+Math.sign(w.angleDelta.y));w.accepted=true}
  }
 }
 component Switch:B{property string key;lit:!!v.c[key];onGo:v.edit(key,lit?0:1)}
 component Step:Row{
  id:stepper;property var items:[];property int selected:0;property real span:204
  signal choose(int n)
  spacing:2
  function move(delta){if(items.length>0)choose((selected+delta+items.length)%items.length)}
  B{width:30;label:"‹";fs:21;onGo:stepper.move(-1)}
  B{width:stepper.span-64;label:stepper.items[stepper.selected]||"—";onGo:stepper.move(1)}
  B{width:30;label:"›";fs:21;onGo:stepper.move(1)}
 }
 component Label:T{font.pixelSize:12;font.letterSpacing:1.2;color:v.quiet;height:22}
 component NumberEntry:Rectangle{
  id:num;property string key;property string title
  color:v.ink;height:36;width:99
  T{x:7;height:36;text:num.title;color:v.quiet;font.pixelSize:13}
  TextInput{x:29;width:parent.width-34;height:36;text:String(v.c[num.key]||0);font.family:"Consolas";font.pixelSize:15;selectByMouse:true;color:v.paper
   validator:IntValidator{bottom:num.key==="width"?128:num.key==="height"?64:-20000;top:num.key==="width"?7680:num.key==="height"?4320:20000}
   horizontalAlignment:TextInput.AlignRight;verticalAlignment:TextInput.AlignVCenter
   onEditingFinished:{if(acceptableInput)v.edit(num.key,Number(text));else text=String(v.c[num.key]||0);focus=false}
   Keys.onEscapePressed:{text=String(v.c[num.key]||0);focus=false}
  }
 }
 component Monitor:Rectangle{
  id:mon;property bool live:false
  width:352;height:198;color:"black"
  WallMonitor{
   anchors.centerIn:parent
   readonly property real ratio:v.stats.output?v.stats.output[0]/v.stats.output[1]:16/9
   width:Math.min(mon.width,mon.height*ratio);height:Math.min(mon.height,mon.width/ratio)
   feed:v.stats.feed||"";cue:!mon.live
  }
  N{anchors.centerIn:parent;visible:!v.linked;text:"Waiting for renderer"}
 }
 Item{visible:v.ready;anchors.fill:parent
  Rectangle{width:374;height:588;color:v.panel
   Label{x:11;y:5;text:"PROGRAM";color:v.stats.black?v.red:v.mint}
   T{x:105;y:4;height:23;width:170;text:v.names[v.stats.active]||v.names[v.c.live]||""}
   N{x:260;y:5;width:102;height:22;horizontalAlignment:Text.AlignRight;color:v.stats.black?v.red:v.mint;text:v.stats.black?"BLACK":v.stats.mode||v.stats.shared?"PROGRAM":"WINDOW"}
   Monitor{x:11;y:31;live:true}
   Row{x:11;y:236;spacing:4
    Switch{width:76;label:"Engine";key:"enabled"}
    Switch{width:76;label:"Freeze";key:"freeze";tone:v.blue}
    Switch{width:112;label:"Wall black";key:"black";tone:v.red}
    B{width:76;label:"Reopen";onGo:v.edit("restart",1)}
   }
   Rectangle{y:280;width:374;height:1;color:v.line}
   Label{x:11;y:287;text:"PREVIEW";color:v.gold}
   T{x:105;y:286;height:23;text:v.names[v.c.cue]||""}
   N{x:215;y:287;width:146;height:22;horizontalAlignment:Text.AlignRight;text:"Next  "+(v.names[v.pending>=0?v.pending:v.queued>=0?v.queued:v.stats.loop?v.c.cue:v.c.auto?v.stats.upcoming:v.c.cue]||"—")}
   Monitor{x:11;y:314}
   Row{x:11;y:525;spacing:4
    B{width:50;height:50;label:"‹";fs:25;enabled:!v.c.freeze&&!v.c.hold;onGo:v.edit("prev",0)}
    B{width:50;height:50;label:"›";fs:25;enabled:!v.c.freeze&&!v.c.hold;onGo:v.edit("next",0)}
    Switch{width:77;height:50;key:"hold";label:"Hold";tone:v.gold}
    B{width:163;height:50;label:v.pending>=0?"QUEUED":"GO   →";lit:true;tone:v.gold;fs:19;enabled:!!v.c.enabled&&!v.c.freeze&&!v.c.hold&&!(v.desk&&v.desk.frozen);onGo:v.edit("go",0)}
   }
   Rectangle{x:11;y:580;height:2;width:352*(v.stats.phase||0);color:v.mint}
  }
  Rectangle{x:377;width:647;height:588;color:v.panel
   Label{x:13;y:10;text:"VISUAL LIBRARY"}
   N{x:161;y:9;height:24;text:v.choices.length+" / "+(v.filter===0?10:v.names.length)}
   Rectangle{x:238;y:6;width:178;height:31;color:v.ink
    TextInput{id:search;x:9;width:150;height:31;font.pixelSize:15;font.family:"Segoe UI";color:v.paper;selectByMouse:true;clip:true;verticalAlignment:TextInput.AlignVCenter
     T{anchors.fill:parent;visible:!parent.text;text:"Search presets";color:v.quiet;font.weight:Font.Normal}
    }
    T{x:157;height:31;text:"×";visible:!!search.text;MouseArea{anchors.fill:parent;onClicked:search.clear()}}
   }
   Step{x:429;y:5;items:v.labels;selected:v.energy;onChoose:n=>v.energy=n}
   Row{x:12;y:46;spacing:3
    Repeater{model:v.banks;B{width:[58,104,97,96,81,62,107][index];label:modelData;lit:v.filter===index;onGo:v.filter=index}}
   }
   GridView{id:grid;x:12;y:91;width:628;height:429;clip:true;cellWidth:157;cellHeight:108;model:v.choices;boundsBehavior:Flickable.StopAtBounds
    delegate:Rectangle{id:tile;required property int modelData;property int n:modelData
     width:151;height:102;color:v.ink
     Image{anchors.top:parent.top;width:151;height:78;fillMode:Image.PreserveAspectCrop;source:v.stats.feed?v.endpoint+"/"+tile.n+".jpg?v="+v.stats.feed:"";asynchronous:true}
     Rectangle{anchors.fill:parent;color:"transparent";border.width:2;border.color:v.stats.active===tile.n?v.mint:v.c.cue===tile.n?v.gold:hover.containsMouse?v.quiet:"transparent"}
     T{x:8;y:78;height:22;text:v.names[tile.n]||"";font.pixelSize:14;color:tile.n===v.stats.active?v.mint:tile.n===v.c.cue?v.gold:v.paper}
     Rectangle{x:5;y:5;width:38;height:18;color:tile.n===v.stats.active?v.mint:v.gold;visible:tile.n===v.stats.active||tile.n===v.c.cue
      T{anchors.centerIn:parent;font.pixelSize:11;color:v.ink;text:tile.n===v.stats.active?"LIVE":"CUE"}
     }
     MouseArea{id:hover;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:v.edit("cue",tile.n)}
     T{x:121;y:74;width:29;height:27;horizontalAlignment:Text.AlignHCenter;text:v.c.fav&&v.c.fav.includes(tile.n)?"★":"☆";color:text==="★"?v.gold:v.quiet;font.pixelSize:17
      MouseArea{anchors.fill:parent;onClicked:v.edit("star",tile.n)}
     }
    }
   }
   Rectangle{x:326;y:417;width:304;height:99;color:"#1a1c20";visible:v.filter===0&&v.choices.length<=10
    Label{x:9;y:3;text:"MARQUEE    /    8 BEATS"}
    Rectangle{x:9;y:28;width:286;height:29;color:v.ink
     TextInput{id:headline;anchors.fill:parent;anchors.leftMargin:9;verticalAlignment:TextInput.AlignVCenter;text:v.c.headline||"DANCE";font.family:"Segoe UI";font.pixelSize:15;color:v.paper;selectByMouse:true;maximumLength:18
      onEditingFinished:if(text.trim()&&text.trim()!==v.c.headline)v.edit("headline",text.trim())
     }
    }
    B{x:9;y:62;width:109;height:30;label:"Cue title";onGo:{if(headline.text!==v.c.headline)v.edit("headline",headline.text);v.edit("cue",31)}}
    B{x:123;y:62;width:172;height:30;label:"Start countdown";tone:v.gold;enabled:!v.c.freeze&&!v.c.hold&&!!v.c.enabled&&!v.c.black&&!(v.desk&&v.desk.black);onGo:{if(headline.text!==v.c.headline)v.edit("headline",headline.text);v.edit("countdown",1)}}
   }
   Rectangle{x:639;y:91+429*grid.visibleArea.yPosition;width:3;height:429*grid.visibleArea.heightRatio;color:v.quiet;visible:grid.contentHeight>429}
   Rectangle{y:525;width:647;height:63;color:"#2b2e31"
    Switch{x:12;y:12;width:120;height:39;key:"auto";label:"Autopilot"}
    Step{x:145;y:14;span:236;items:v.trans;selected:v.c.transition||0;onChoose:n=>v.edit("transition",n)}
    F{x:400;y:10;width:229;key:"duration";label:"Transition";lo:100;hi:8000;unit:" ms";enabled:v.c.transition!==7;opacity:enabled?1:.4}
   }
  }
  Rectangle{x:1027;width:450;height:588;color:v.panel
   Row{x:10;y:7;spacing:3
    Repeater{model:["Mix","Sync","Audio","Auto","Output"];B{width:83;label:modelData;lit:v.tab===index;onGo:v.tab=index}}
   }
   Item{x:13;y:52;visible:v.tab===0
    Repeater{model:[["master","Wall master"],["overall","Overall show"],["speed","Speed",0,250],["complexity","Complexity"],["contrast","Contrast",50,180],["scale","Scale",25,240],["rotation","Rotation",-180,180,"°"],["camera","Camera travel"],["beat","Beat"],["sensitivity","Audio response"]]
     F{x:index%2*220;y:Math.floor(index/2)*45;key:modelData[0];label:modelData[1];lo:modelData[2]||0;hi:modelData[3]||100;unit:modelData[4]||"%"}
    }
    Switch{y:229;key:"follow";label:"Follow colour";width:140}
    F{x:164;y:228;width:255;key:"tint";label:"Palette sync"}
    Repeater{model:["primary","secondary"]
     Row{y:274+index*33;spacing:4;property string k:modelData
      Rectangle{width:75;height:28;color:v.c[modelData]?"#"+v.c[modelData]:"black"
       TextInput{anchors.fill:parent;verticalAlignment:TextInput.AlignVCenter;horizontalAlignment:TextInput.AlignHCenter;text:v.c[parent.parent.k]||"";color:parent.color.hslLightness>.5?"black":"white";font.family:"Consolas";font.pixelSize:15;selectByMouse:true;maximumLength:6;onEditingFinished:v.edit(parent.parent.k,text)}
      }
      Repeater{model:["ef3648","ff8640","ffd585","fff5db","91ffd8","2bdfcc","48bdff","416afe","7950ed","c052fc","fa5187"]
       Rectangle{width:27;height:28;color:"#"+modelData;MouseArea{anchors.fill:parent;onClicked:v.edit(parent.parent.k,modelData)}}
      }
     }
    }
   }
   Item{x:13;y:52;visible:v.tab===1
    F{key:"sync";label:"Lighting FX"}
    F{x:220;key:"direction";label:"Direction"}
    Label{y:46;text:"LEFT GROUP"}
    Label{x:220;y:46;text:"RIGHT GROUP"}
    Repeater{model:["regionL","regionR"];Step{x:index*220;y:72;items:v.groupNames;selected:v.groupMasks.indexOf(v.c[modelData]);property string k:modelData;onChoose:n=>v.edit(k,v.groupMasks[n])}}
    Label{y:119;text:"EFFECT MAPPING"}
    Step{x:190;y:113;span:232;items:Object.keys(v.c.mapping||{});selected:items.indexOf(v.mapName);onChoose:n=>v.mapName=items[n]}
    Repeater{model:["Brightness","Scale","Velocity","Camera zoom","Attack","Release"]
     F{x:index%2*220;y:157+Math.floor(index/2)*45;key:"map";label:modelData;val:v.c.mapping?v.c.mapping[v.mapName][index]:0;hi:index<4?100:2000;unit:index<4?"%":" ms";apply:n=>v.edit("map",[v.mapName,index,n],true)}
    }
    Switch{y:296;key:"echo";width:177;label:"Wall strobe link";tone:v.gold}
    F{x:193;y:293;width:224;key:"delay";lo:-120;hi:500;unit:" ms";label:"Wall offset"}
   }
   Item{x:13;y:52;visible:v.tab===2
    Label{text:"WASAPI   /   CAPTURE ONLY"}
    Step{y:29;span:422;items:["Windows playback"].concat(v.devices.map(d=>d[1]));selected:1+v.devices.findIndex(d=>d[0]===v.c.device);onChoose:n=>v.edit("device",n?v.devices[n-1][0]:-1)}
    Label{y:77;text:"CHANNELS"}
    Label{x:220;y:77;text:"FFT WINDOW"}
    Step{y:104;property var device:v.devices.find(d=>d[0]===v.c.device)
     items:Array.from({length:Math.max(1,(device?device[2]:2)-1)},(_,i)=>device&&device[2]===1?"Mono":(i+1)+" + "+(i+2));selected:v.c.pair||0;onChoose:n=>v.edit("pair",n)}
    Step{x:220;y:104;items:["1024","2048","4096","8192"];selected:items.indexOf(String(v.c.buffer));onChoose:n=>v.edit("buffer",Number(items[n]))}
    F{y:154;key:"gain";label:"Input gain";unit:" dB";lo:-30;hi:24}
    Switch{x:220;y:154;key:"norm";label:"Auto normalize";width:202}
    F{y:201;key:"bass";label:"Bass"}
    F{x:220;y:201;key:"high";label:"Treble"}
    B{y:250;width:199;label:"Audio analysis";lit:!!(v.desk&&v.desk.audioEnabled);onGo:v.control("audioEnabled",lit?0:1)}
    N{x:220;y:257;text:"Flux  "+(v.audio.flux||0).toFixed(3)}
    N{y:288;text:"Beat fit  "+Math.round((v.audio.phaseQ||0)*100)+"%     Energy   "+(v.audio.energy||0).toFixed(2)+" / "+(v.audio.long||0).toFixed(2)}
    Row{y:310;spacing:4
     Repeater{model:["Sub","Bass","Low mid","Mid","Hi mid","High"];Item{width:67;height:32
      N{font.pixelSize:12;text:modelData}
      Rectangle{y:18;width:64;height:5;color:v.ink;Rectangle{height:5;width:64*(v.audio.bands?v.audio.bands[index]:0);color:v.mint}}
     }}
    }
   }
   Item{x:13;y:52;visible:v.tab===3
    Label{text:"SCENE SELECTION"}
    Step{y:30;span:421;items:["All styles","Architecture","Particle space","Sculpture","Pop / sunset"];selected:v.c.style||0;onChoose:n=>v.edit("style",n)}
    F{y:82;key:"residence";label:"Minimum stay";lo:12;hi:240;unit:" s"}
    F{x:220;y:82;key:"bias";label:"Energy bias";lo:-2;hi:2;unit:""}
    Rectangle{y:133;width:422;height:1;color:v.line}
    Switch{y:146;key:"linkLoops";width:168;label:"Link AutoLoops"}
    N{x:183;y:153;width:235;text:v.stats.loop?"Playing   "+v.stats.loop:v.c.linkLoops?"Ready on loop launch":"Manual scenes"}
    Step{y:194;span:422;items:v.desk&&v.desk.loopNames?v.desk.loopNames:[];selected:v.loopIndex;onChoose:n=>v.loopIndex=n}
    N{y:239;width:422;elide:Text.ElideRight;color:v.blue;text:v.mapped>=0?"Custom   /   "+v.names[v.mapped]:"Score   /   "+((v.defaults[v.loopIndex]||[]).map(i=>v.names[i]).filter((n,i,a)=>i===0||n!==a[i-1]).join(" → "))}
    B{y:266;width:247;label:"Assign cue   /   "+(v.names[v.c.cue]||"");tone:v.gold;onGo:v.edit("bind",[v.loopIndex,v.c.cue])}
    B{x:254;y:266;width:168;label:"Restore score";enabled:v.mapped>=0;onGo:v.edit("bind",[v.loopIndex,-1])}
    N{y:312;width:422;font.pixelSize:13;text:"GO overrides a playing loop. Relink here to follow."}
   }
   Item{x:13;y:52;visible:v.tab===4
    Step{span:422;items:(v.stats.displays||[]).map((a,i)=>"Display "+(i+1)+"    "+a[2]+" × "+a[3]);selected:v.c.display||0;onChoose:n=>v.edit("display",n)}
    Row{y:42;spacing:4;Repeater{model:["Window","Fullscreen","Borderless"];B{width:138;label:modelData;lit:v.c.mode===index;onGo:v.edit("mode",index)}}}
    Row{y:83;spacing:8;Repeater{model:["width","height","left","top"];NumberEntry{key:modelData;title:["W","H","X","Y"][index]}}}
    Repeater{model:[["fit","Output scale",25,300],["safe","Inset",0,40],["cropX","Crop X",0,45],["cropY","Crop Y",0,45],["quality","Render scale",35,100],["ceiling","Brightness cap",0,87]]
     F{x:index%2*220;y:128+Math.floor(index/2)*42;key:modelData[0];label:modelData[1];lo:modelData[2];hi:modelData[3]}
    }
    Row{y:262;spacing:4
     Switch{width:88;key:"flipX";label:"Flip X"}
     Switch{width:88;key:"flipY";label:"Flip Y"}
     B{width:68;label:((v.c.turn||0)*90)+"°";onGo:v.edit("turn",(v.c.turn+1)%4)}
     Step{span:166;items:["Program","Grid","Grey","RGB"];selected:v.c.pattern||0;onChoose:n=>v.edit("pattern",n)}
    }
    Switch{y:303;key:"spout";width:129;label:v.c.spout?(v.stats.shared?"Spout live":"Spout pending"):"Spout"}
    N{x:140;y:313;text:"Esc → window   "+(v.stats.render||[]).join(" × ")}
   }
   Rectangle{y:399;width:450;height:189;color:"#191b1e"
    N{x:12;y:8;width:300;elide:Text.ElideRight;text:(v.desk?v.desk.audioState:"")+"   "+(v.desk?v.desk.audioDevice:"");font.pixelSize:13}
    N{x:321;y:8;text:(v.desk&&v.desk.audioState==="tracking"?v.desk.audioBpm:"—")+" BPM  "+Math.round(100*(v.audio.confidence||0))+"%";color:v.blue;font.pixelSize:13}
    Canvas{id:scope;x:12;y:31;width:298;height:49
     onPaint:{
      let g=getContext("2d");g.clearRect(0,0,width,height)
      g.strokeStyle="#596068";g.beginPath();g.moveTo(0,24);g.lineTo(140,24);g.stroke()
      let w=v.audio.wave||[],f=v.audio.spec||[]
      g.strokeStyle="#77c5b2";g.beginPath()
      for(let i=0;i<w.length;i++)g.lineTo(i*140/w.length,24+w[i]*23)
      g.stroke();g.fillStyle="#729abe"
      for(let j=0;j<f.length;j++)g.fillRect(152+j*3.3,48-46*f[j],2,46*f[j])
     }
    }
    Repeater{model:2;Rectangle{x:320;y:35+index*13;width:116;height:7;color:"#3b3d42"
     Rectangle{height:7;width:parent.width*Math.min(1,Math.max(0,1+Math.log10(Math.max(.001,v.audio.rms?v.audio.rms[index]:0))/3));color:v.mint}
     Rectangle{height:7;width:2;x:114*Math.min(1,Math.max(0,1+Math.log10(Math.max(.001,v.audio.peak?v.audio.peak[index]:0))/3));color:v.gold}
    }}
    N{x:320;y:65;text:(v.labels[v.stats.energy]||"—")+"  "+(v.stats.stage||"");font.pixelSize:13}
    N{x:12;y:90;width:425;text:(v.stats.source||"No link")+(v.stats.phrase!=null?"  ~"+(Math.floor(v.stats.phrase)+1)+"/8":"")+"   /   "+((v.stats.effects||[]).join("  ")||"No active FX");color:v.paper}
    N{x:12;y:112;width:425;text:"Wall   /   "+((v.stats.layers||[]).join("  ")||"Base motion")}
    Rectangle{y:138;width:450;height:1;color:v.line}
    Rectangle{x:13;y:154;width:8;height:8;radius:4;color:v.linked?v.mint:v.red}
    N{x:31;y:149;width:412;text:v.linked?v.stats.output.join("×")+"   "+v.stats.fps+" fps   "+v.stats.ms+" ms   GPU "+(v.stats.gpu<0?"—":v.stats.gpu+"%"):"Renderer offline   /   Reopen";color:v.linked?v.mint:v.red}
    Rectangle{x:12;y:180;width:424;height:2;color:v.line;Rectangle{width:parent.width*(v.desk?v.desk.count%1:0);height:2;color:v.gold}}
   }
  }
 }
}
