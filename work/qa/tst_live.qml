import QtQuick
import QtTest

Item {
 width:1600
 height:840

 Deck {id:desk;anchors.fill:parent;token:"TEST_TOKEN"}
 TestCase {
  name:"LiveDesk"
  when:windowShown
  function findWidget(item,match){
   if(!item.visible)return null
   if(match(item))return item
   for(let child of item.children){
    let result=findWidget(child,match)
    if(result)return result
   }
   return null
  }
  function button(label){
   let target=findWidget(desk,o=>o.label===label&&o.go!==undefined)
   verify(!!target,"Missing "+label)
   return target
  }
  function press(label){
   let b=button(label)
   verify(b.enabled,label+" disabled")
   mouseClick(b)
   wait(105)
  }
  function test_operation(){
   tryCompare(desk,"online",true,3000)
   let s=desk.snapshot
   verify(!button("Hold").enabled)
   press("Go live")
   tryCompare(s,"live",true)
   press("Spots");compare(s.mask,15)
   let hold=button("Hold")
   mousePress(hold)
   tryVerify(()=>s.held.includes(8))
   mouseRelease(hold)
   tryVerify(()=>!s.held.includes(8))
   press("Strobe");tryCompare(s,"locked",true)
   press("Locked");tryCompare(s,"strobing",false)
   let gate=button("Strobe")
   mousePress(gate);wait(420);verify(s.strobing&&!s.locked)
   mouseRelease(gate);tryCompare(s,"strobing",false)
   press("BLACKOUT");compare(s.black,true);verify(!button("Hold").enabled)
   press("RESTORE");compare(s.black,false)
   press("Tap pulse");press("Faster  2×");compare(s.division,1)
   press("End roll");compare(s.pulse,0)
   button("Mute").forceActiveFocus()
   keyClick(Qt.Key_Return);tryCompare(s,"mute",15)
   keyClick(Qt.Key_Space);tryCompare(s,"mute",0)
   mouseClick(desk,355,25);tryCompare(desk,"screen",3)
   let operator=findChild(desk,"wookieOperator")
   verify(!!operator)
   verify(!operator.armed&&!operator.sending)
   verify(!operator.hasPosition)
   operator.storePosition()
   verify(!operator.hasPosition)
   for(let j=0;j<7;j++)findChild(desk,"cueField"+j).text=String(j+1)
   operator.storePosition()
   tryCompare(operator,"hasPosition",true)
   verify(operator.draftDefault)
   operator.loadDefault()
   compare(operator.settings().length,0)
   verify(!operator.armed&&!operator.sending)
   operator.loadPosition()
   desk.cmd("outputRoute","Micro")
   tryCompare(s,"outputRoute","Micro")
   operator.saveDefault()
   tryCompare(operator,"draftDefault",false)
   desk.cmd("outputRoute","Art-Net")
   tryCompare(s,"outputRoute","Art-Net")
   tryCompare(operator,"saving",false)
   findChild(desk,"cueField0").text=""
   operator.loadDefault()
   compare(operator.settings().join(","),"1,2,3,4,5,6,7")
   verify(!operator.armed&&!operator.sending)
   let keyBefore=operator.positionKey
   desk.cmd("aim",3)
   tryVerify(()=>operator.positionKey!==keyBefore)
   verify(!operator.hasPosition&&!operator.armed&&!operator.sending)
   compare(operator.settings().length,0)
   desk.cmd("aim",1)
   tryCompare(operator,"positionKey",keyBefore)
   operator.loadPosition()
   compare(operator.settings().length,7)
   verify(!operator.armed&&!operator.sending)
   let pad=findWidget(desk,o=>o.aimAt!==undefined)
   verify(!!pad)
   mousePress(pad,160,52)
   mouseMove(pad,225,182,32)
   mouseRelease(pad,225,182)
   tryVerify(()=>s.lanes[0].xy!==null)
   tryCompare(desk,"dragging",0)
   compare(s.lanes[0].xy[0],10.7)
   compare(s.lanes[0].xy[1],-39.7)
   verify(!operator.hasPosition&&!operator.sending)
   desk.cmd("page",5)
   tryCompare(desk,"screen",5)
   press("Strobe · Sync FX");tryCompare(s,"fxStrobe",false)
   press("Strobe · FX dark");tryCompare(s,"fxStrobe",true)
   press("50 ms");tryCompare(s,"fxLead",2)
   press("25 ms");tryCompare(s,"fxLead",1)
   mouseClick(desk,150,24);tryCompare(s,"page",1)
   let fixture=button("Hit")
   mousePress(fixture)
   tryVerify(()=>s.held.includes(0))
   desk.cmd("page",3)
   tryCompare(desk,"screen",3)
   tryVerify(()=>!s.held.includes(0))
   mouseRelease(desk,180,405)
   let intensity=findWidget(desk,o=>o.label==="Intensity")
   verify(!!intensity)
   mouseClick(intensity,Math.round(intensity.width*.5),30)
   tryCompare(intensity,"value",50)
   intensity.forceActiveFocus()
   for(let j=0;j<8;j++)keyClick(Qt.Key_Right,Qt.NoModifier,0)
   wait(250)
   compare(intensity.value,58)
   let rate=findWidget(desk,o=>o.param==="strobeRate")
   let old=rate.raw
   for(let j=0;j<8;j++)mouseWheel(rate,52,48,0,120,Qt.NoButton,Qt.NoModifier,0)
   wait(250)
   fuzzyCompare(rate.raw,old+0.8,0.01)
   let gm=findWidget(desk,o=>o.main===true)
   verify(!!gm)
   mousePress(gm,38,95)
   mouseMove(gm,38,295,15)
   mouseRelease(gm,38,295)
   wait(200)
   let previous=gm.value
   for(let j=0;j<8;j++)mouseWheel(gm,33,212,0,120,Qt.NoButton,Qt.NoModifier,0)
   wait(250)
   compare(gm.value,previous+8)
   gm.forceActiveFocus();keyClick(Qt.Key_Down);tryCompare(gm,"value",previous+7)
   let bpm=s.bpm, plus=button("+")
   for(let j=0;j<6;j++)mouseClick(plus,18,18,Qt.LeftButton,Qt.NoModifier,0)
   wait(300)
   compare(s.bpm,bpm+6)
   let minus=button("−")
   for(let j=0;j<6;j++)mouseClick(minus,18,18,Qt.LeftButton,Qt.NoModifier,0)
   tryCompare(s,"bpm",bpm)
   let initial=s.bpm
   let x=7
   for(let i of [0,1,2,3,4,5,7,8,6,9,10]){
    let width=[88,108,97,111,118,102,102,99,104,121,99][i]
    mouseClick(desk,x+width/2,24);x+=width
    if(i===10)tryCompare(desk,"visuals",true)
    else tryCompare(s,"page",i)
    verify(s.live);compare(s.mask,15);compare(s.bpm,initial)
   }
   let visual=findWidget(desk,o=>o.primed!==undefined)
   verify(!!visual);tryCompare(visual,"primed",true)
   let wall=findWidget(desk,o=>o.key==="master")
   verify(!!wall)
   let start=wall.shown
   for(let j=0;j<8;j++)mouseWheel(wall,87,28,0,120,Qt.NoButton,Qt.NoModifier,0)
   wait(400)
   compare(visual.c.master,start+8)
   for(let [i,name] of ["Mix","Sync","Audio","Auto","Output"].entries()){
    press(name);compare(visual.tab,i)
   }
   press("Wall black");tryCompare(visual.c,"black",1)
   press("Wall black");tryCompare(visual.c,"black",0)
   mouseClick(desk,40,24);tryCompare(s,"page",0)
   press("Banks");tryCompare(s,"page",1)
   for(let i of [6,7,5,4,3,2,1,0]){
    let key=findWidget(desk,o=>o.label===desk.banks[i]&&o.width===86&&o.go!==undefined)
    verify(!!key,"Bank "+i)
    mouseClick(key);tryCompare(s,"bank",i)
    verify(s.live);compare(s.mask,15);compare(s.bpm,initial)
   }
   mouseClick(desk,40,24);tryCompare(s,"page",0)
   press("Stop all");tryCompare(s,"live",false)
  }
 }
}
