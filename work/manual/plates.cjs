const fs=require('fs'),{Resvg}=require('@resvg/resvg-js'),PDF=require('pdfkit'),draw=require('svg-to-pdfkit')
process.chdir('../../outputs/Live')
const photo='data:image/png;base64,'+fs.readFileSync('Preview/X-Touch.png').toString('base64'),pdf=new PDF({size:[900,600],margin:0,autoFirstPage:false})
pdf.pipe(fs.createWriteStream('X-Touch.pdf'))
const ink='#152333',red='#c44122',blue='#006282',muted='#46596b',green='#00695b'
let s=''
function box(x,y,w,h,fill,stroke='none',sw=1,r=0){s+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>'}
function text(x,y,t,z=22,c=ink,b=0,a='start'){s+='<text x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+z+'" font-weight="'+(b?'bold':'normal')+'" text-anchor="'+a+'" font-family="Arial">'+t+'</text>'}
function line(d,c,w=2){s+='<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="none" stroke-linejoin="round"/>'}
function pin(x,y,n,c,r=18){s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="white" stroke-width="2.5"/>';text(x,y+6,String(n).padStart(2,'0'),17,'white',1,'middle')}
function start(n,title,desc){s='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1800" height="1200" viewBox="0 0 1800 1200">'
box(0,0,1800,1200,'white');box(40,34,8,90,red);text(68,53,'QLC+    /    LIVE LIGHTING                                          X-TOUCH     •     MC USB',18,blue,1)
text(68,111,title,46,ink,1);text(1755,57,'CONTROL REFERENCE      /      0'+n+'   OF   04',18,muted,1,'end')
text(1755,107,desc,22,muted,0,'end');line('M40 143H1760',ink,2);line('M40 1140H1760','#bbc7cf')
text(43,1176,'BEHRINGER X-TOUCH     /     FULL SIZE',18,muted,1)
text(1757,1176,'Custom lighting assignments    •    Printed key names shown on the hardware',18,muted,0,'end')}
function pic(x,y,w,h,sx,sy,k){s+='<svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" viewBox="'+sx+' '+sy+' '+w/k+' '+h/k+'" preserveAspectRatio="none" overflow="hidden"><image xlink:href="'+photo+'" width="1200" height="931"/></svg>'}
function end(n){s+='</svg>';let r=new Resvg(s,{font:{fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],loadSystemFonts:false,defaultFontFamily:'Arial'}})
let buf=r.render().asPng();fs.writeFileSync('Preview/X-Touch-0'+n+'.png',buf)
fs.writeFileSync('../../work/manual/proof'+n+'.png',new Resvg(s,{fitTo:{mode:'width',value:900}}).render().asPng())
pdf.addPage();pdf.image(buf,0,0,{width:900,height:600})}
start(1,'Control surface overview','Follow the numbered lines to the matching control.')
pic(300,192,1200,808,0,0,1)
let rows=[
[100,99,'Encoders','Turn to adjust parameters.','Push to select groups.'],
[95,166,'LCD strips','Bank, assignment and','current fader value.'],
[112,224,'REC','Hold a fixture accent.'],
[112,260,'SOLO','Bank-specific effect.'],
[112,298,'MUTE','Bank-specific preset.'],
[112,335,'SELECT','Toggle one fixture.'],
[96,520,'Faders 1–8','Fixture levels, parameters,','color or playback levels.'],
[761,540,'MAIN','Grand master in all banks.']]
let ry=[275,363,445,519,593,668,798,951]
rows.forEach(([x,y,a,b,d],i)=>{
let X=x+300,Y=y+192,ex=i===7?1050:X-19
let path=i===7?'M281 951H333V979H1061V'+(Y+24):'M281 '+ry[i]+'H'+(318+4*i)+'L'+(X-27)+' '+Y+'H'+ex
line(path,'white',6);line(path,blue,2.7);pin(267,ry[i],i+1,blue)
box(X-18,Y-18,36,36,'none','#5ed5ff',3,5)
text(39,ry[i]-6,a,22,ink,1);text(39,ry[i]+20,b,17,muted);if(d)text(39,ry[i]+42,d,17,muted)
})
let right=[[812,208,333,42,'View keys','Select groups, colors','and extra effects.'],[812,276,333,44,'F1–F8','Select a color.'],[812,325,333,93,'Performance keys','Pulse, drop and strobe.','See page 2.'],[812,428,333,105,'Transport','Blackout, tap and output.'],[812,539,115,43,'Fader Bank','Switch between banks.'],[812,586,115,39,'Channel','Halve or double FX speed.'],[949,574,166,171,'Jog wheel','BPM or strobe rate.']]
right.forEach(([x,y,w,h,a,b,d],i)=>{
let X=x+300,Y=y+192,j=[370,463,552,664,744,824,950][i],k=Y+h/2
box(X,Y,w,h,'none','#ffb18d',3,6)
let path=i===4||i===5?'M'+(X+w)+' '+(Y+8)+'H1437L1518 '+j:'M'+(X+w)+' '+k+'H1470L1518 '+j
line(path,'white',6);line(path,red,2.7);pin(1522,j,i+9,red)
text(1551,j-6,a,21,ink,1);text(1551,j+20,b,16,muted);if(d)text(1551,j+42,d,16,muted)
})
box(40,1031,1720,80,'#eff4f7');text(65,1081,'QUICK START',20,blue,1);text(266,1081,'Push encoder 2 for spots. Press F3 for blue. In bank 1, press strip 5 MUTE for Wave. PLAY toggles output.',23,ink)
end(1)
start(2,'Performance controls','Right panel   /   Lighting actions follow the printed keys.')
pic(480,182,840,780,795,200,2.25)
let defs=[[828,354,'SHIFT','House'],[879,354,'OPTION','Festival'],[828,395,'CONTROL','Minimal'],[879,395,'ALT','Outro'],[928,354,'READ/OFF','Tap pulse'],[977,354,'WRITE','Halve interval'],[1026,354,'TRIM','Double interval'],[928,395,'TOUCH','Trigger the lighting drop'],[977,395,'LATCH','End roll'],[1026,395,'GROUP','Hold strobe'],[1075,354,'SAVE','Toggle strobe lock'],[1075,395,'CANCEL','Stop strobe'],[828,457,'MARKER','Play Faded'],[879,457,'NUDGE','Play Save The World'],[928,457,'CYCLE','Blackout'],[977,457,'DROP','Resync beat'],[1026,457,'REPLACE','Clear selected effects'],[1075,457,'CLICK','Tap BPM'],[1125,457,'SOLO','Single hit'],[841,510,'REWIND','Reset rig'],[909,510,'FORWARD','Clear selected effects'],[977,510,'STOP','Stop all'],[1045,510,'PLAY','Toggle live output'],[1112,510,'RECORD','Hold accent']]
defs.forEach(([x,y,a,b],i)=>{
let c=i<4?blue:i<9?green:i<12?red:blue
let px=480+(x-795)*2.25,py=182+(y-200)*2.25
box(px-30,py-29,60,58,'none','white',2.5,7)
pin(px+32,py+21,i+1,c,19)
let X=i<12?65:1376,Y=212+(i%12)*64
pin(X,Y,i+1,c);text(X+32,Y-4,a,18,c,1);text(X+32,Y+23,b,22,ink,1)
})

box(1191,500,60,58,'none','white',2.5,7);pin(1254,552,25,blue,19)
pin(1376,980,25,blue);text(1408,976,'UNDO',18,blue,1);text(1408,1003,'Previous scene mix',22,ink,1)
box(40,1030,1720,80,'#f9eee8');text(64,1080,'STROBE',20,red,1);text(215,1080,'GROUP and SAVE act immediately in Live preview. CANCEL stops either mode. Jog adjusts Hz while active.',22,ink)
end(2)
start(3,'Channel strip assignments','Read each column vertically. Bank changes affect SOLO, MUTE and faders.')
pic(270,180,1230,555,47,45,1.8)
let names=['All','Spots','PARs','Inner','Outer','Left','Right','None'],keys=['Level','Travel','Depth','Phase','Attack','Release','Fade','Hit']
for(let j=0;j<8;j++){
 let x=270+(96+j*83-47)*1.8
 box(x-64,188,128,168,'none','#71daca',3,10)
 box(x-62,371,124,63,'#102b33','#71daca',2,5)
 text(x,395,keys[j],19,'white',1,'middle');text(x,420,names[j],18,'#8feadb',0,'middle')
 text(x-25,703,(j<4?'S0':'P0')+(j%4+1),17,'white',1,'middle')
}
for(let [i,y] of [223,261,298,335].entries()){
 let Y=180+(y-45)*1.8
 box(350,Y-29,1150,58,'none',i===3?'#7ce4d1':'#ffce87',2,5);line('M206 '+Y+'H365',blue,3)
 text(45,Y+7,['REC','SOLO','MUTE','SELECT'][i],24,blue,1)
}
text(43,270,'TURN',22,green,1);text(43,302,'Parameter',21,ink);text(43,381,'PUSH',22,green,1);text(43,413,'Selection',21,ink)
text(1535,266,'ENCODERS',18,green,1);text(1535,298,'All banks',20,ink)
text(1535,496,'Fixture hit',20,ink);text(1535,575,'Row A',20,ink);text(1535,641,'Row B',20,ink);text(1535,711,'Toggle fixture',20,ink)
for(let [i,r] of [['BANK','FADERS 1–8','ROW A   /   SOLO','ROW B   /   MUTE'],['01   Fixtures','S01–S04, then P01–P04','Rhythms','Movement'],['02   Parameters','Groups and FX masters','Movement','Aim presets'],['03   Color','RGB, trims, layer rates','Colors','Color pairs'],['04   Playback','Playback levels','Looks','Recall slots'],['05   Motion','Motion path, timing, optics','Movement','Path and direction'],['06   Rhythm','Timing, envelope, pulse','Rhythms','Order and release']].entries()){
 box(40,751+52*i,1720,49,i?'#eff4f7':ink);r.forEach((v,j)=>text([62,419,988,1380][j],783+i*52,v,21,i?ink:'white',!i||!j))
}
end(3)
start(4,'Bank shortcuts','Tap one of the six ENCODER ASSIGN keys for direct access.')
pic(50,191,850,606,712,55,2.88)
pic(50,834,850,242,712,288,2.88)
let notes=['01   Fixtures','05   Motion','03   Color','02   Param','04   Play','06   Rhythm']
for(let [i,x] of [760,803,845,887,930,972].entries()){
 let X=50+(x-712)*2.88
 box(X-46,254,92,87,'none','#71daca',3,6)
 
 box(X-58,394,116,36,'#10333e','#71daca',1,5)
 text(X,418,notes[i],17,'white',1,'middle')
}
let markers=[[761,230,1],[761,335,2]]
for(let [x,y,n] of markers){
 let X=50+(x-712)*2.88,Y=n===2?834+(y-288)*2.88:191+(y-55)*2.88
 box(X-59,Y-52,118,104,'none','#ffb18d',4,8)
 pin(X+58,Y+43,n,red,20)
}
pic(956,191,430,606,793,527,2.58)
pic(1428,191,325,400,924,542,1.49)
const captions=[[1,'GLOBAL VIEW','Move in black'],[2,'FLIP','Freeze motion'],[3,'ARROWS','Nudge by one degree'],[4,'CENTER KEY','Center and remove spread']]
for(let [i,[num,n,d]] of captions.entries()){
 let X=993+397*(i%2),Y=878+128*Math.floor(i/2)
 pin(X,Y,num,i<2?red:blue,21)
 text(X+33,Y-3,n,20,i<2?red:blue,1)
 text(X+33,Y+31,d,22,ink)
}
box(989,470,317,295,'none','#71daca',4,8);pin(1305,469,3,blue,21)
box(1096,572,104,96,'none','#71daca',4,8);pin(1201,570,4,blue,21)
text(1432,639,'JOG WHEEL',20,blue,1)
text(1432,681,'Turn to adjust BPM.',21,ink)
text(1432,718,'During strobe, turn',21,ink)
text(1432,748,'to adjust Hz.',21,ink)
end(4);pdf.end()


