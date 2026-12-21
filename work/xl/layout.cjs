const cfg=require('../../outputs/Live/console.json')
const red='ff5564',mint='50e4b5',gold='ffbe58',blue='6caaff',violet='b59aff',ice='67e3f6'
const names='Home Fixtures Colors Positions Movement Rhythm Shows'.split(' '),tones=[mint,ice,'ff89b9',blue,violet,gold,'b4e56a',gold,mint,ice,violet]
let pages=[],p=-1,row,c
function key(label,icon,k,x=0,tone=c,extra={}){row.push({label,icon,k,x,tone,...extra})}
function list(k,labels,icons,ix){labels.split(' ').forEach((a,i)=>key(a,icons.split(' ')[i],k,ix?ix[i]:i))}
function start(){
 if(row&&row.length!==32)throw Error(p+' '+row.length)
 pages.push(row=[]);c=tones[++p]
 names.forEach((v,i)=>key(v,'layout-dashboard scan palette crosshair orbit audio-lines clapperboard'.split(' ')[i],'nav',i,tones[i]))
 key('Blackout','power','black',0,red)
}
function foot(){key('Stop all','square','stop',0,red);key('Output','radio','live',0,mint)}
function end(){key('Resync','rotate-ccw','sync',0,gold);key('Tap BPM','hand','tap',0,gold)}
function speed(k){
 key('Half','chevrons-left','step',-1,gold,{field:k})
 key('Speed','gauge','speed',k,gold)
 key('Double','chevrons-right','step',1,gold,{field:k})
}
function roll(){
 key('Pulse','activity','pulseTap',0,gold);key('Slower','chevrons-left','shorten',-1,gold)
 key('Faster','chevrons-right','shorten',1,gold);key('Drop','arrow-down-to-line','drop',0,mint)
}
const loops=require('./loops.json')
const icons='swords corner-up-left blocks tornado gauge target arrow-left-right audio-lines atom bomb yin-yang crown waves anchor orbit chart-no-axes-column rotate-ccw flame diamond impact wind route church train-front'.replace('yin-yang','contrast').replace('impact','radio').split(' ')
function pad(i){return {label:loops[i],icon:icons[i],k:'loop',x:i,tone:[mint,violet,gold][Math.floor(i/8)]}}
start()
key('AutoLoops','infinity','page',9,ice)
row.push(pad(0),pad(9),pad(11))
key('Hit','sun','flash',[9,1],gold);key('Disabled','zap','smartGate',['xl',1],red)
key('Clear FX','eraser','clear',0,red);key('End roll','octagon','endPulse',0,red)
key('Presets','layers','page',8,mint)
list('look','Vocal Break Build','mic-vocal eclipse trending-up',[1,2,3]);roll()
foot();speed('rate');key('Tempo','gauge','page',7,gold);end()
start()
for(let j=0;j<2;j++){
 for(let i=0;i<4;i++)key(['Gobo L','Pico L','Pico R','Gobo R','12x3','18x1','PARty','Superfly'][4*j+i],j?'sun':'lamp-ceiling','select',4*j+i,j?gold:ice)
 list('group',j?'PARs Inner Outer None':'Spots Left Right All',j?'sun fold-horizontal unfold-horizontal circle-slash':'lamp-ceiling align-start-vertical align-end-vertical grid-2x2',j?[2,3,4,7]:[1,5,6,0])
}
foot();list('group','Odd Even Invert','columns-3 columns-4 flip-horizontal',[8,9,10]);key('Mute','volume-x','mute',0,red);end()
start()
for(const n of [0,1,4,7,3,2,5,6])key(['White','Red','Blue','Cyan','Amber','Violet','Pink','Green'][n],'circle','color',cfg.colors[n],cfg.colors[n])
;['Ice','Sunset','Lagoon','Neon','Flame','Halo','UV','Jade'].forEach((n,i)=>key(n,'circle','pair',i,c,{pair:cfg.pairs[i].map(j=>cfg.colors[j])}))
foot();list('group','Spots PARs All','lamp-ceiling sun grid-2x2',[1,2,0]);key('Blend','blend','cycle');end()
start()
list('aim','Left Straight Right Offset Tight Fan Cross Focus','arrow-up-left arrow-up arrow-up-right chart-no-axes-column fold-horizontal unfold-horizontal shuffle focus',[6,0,7,8,2,1,3,4])
list('zone','Near Mid Far Level Air High','chevron-down minus chevron-up minus arrow-up-right chevrons-up')
key('Ceiling','arrow-up-from-line','aim',5);key('Freeze','snowflake','freeze')
foot();list('group','Spots All','lamp-ceiling grid-2x2',[1,0]);key('Dark move','moon','darkMove');key('Still','pause','motion',0);end()
start()
list('motion','Sweep Split Scissor Lift Orbit Eight Wave Ripple Bloom Parallel Cascade Ellipse','move-horizontal split scissors move-vertical orbit infinity waves radio flower-2 move-horizontal chart-no-axes-column circle',[1,2,8,9,3,4,5,6,7,10,11,12])
key('Mirror','flip-horizontal','toggle','mirror');key('Reverse','repeat','toggle','reverse')
key('Size −','minimize-2','size',-1);key('Size +','maximize-2','size',1)
foot();speed('mrate');key('Still','pause','motion',0);end()
start()
list('beat','L-R In-out Chase Back Skip Bounce Pairs Roll','arrow-left-right fold-horizontal fast-forward rewind skip-forward arrow-up-down columns-2 waves',[1,2,3,4,5,7,8,9])
key('Pulse FX','heart-pulse','beat',6);key('Beat off','circle-slash','beat',0);key('Hit','sun','flash',[9,1]);key('End roll','octagon','endPulse',0,red);roll()
foot();speed('brate');key('Clear FX','eraser','clear',0,red);end()
start()
key('Faded','play','show',61,ice);key('WINSON','play','show',161,violet);key('Stop show','square','stopShow',0,red);key('Undo','undo-2','undo')
list('look','Atmos Break Peak Outro','cloud eclipse mountain sunset',[0,2,5,11])
const memories=require('../../outputs/Live/desk-memory.json')
for(let i=0;i<8;i++)key('Cue 0'+(i+1),'bookmark','recallScene',i,c,{name:memories.names[i]||''})
foot();list('group','Spots PARs All','lamp-ceiling sun grid-2x2',[1,2,0]);key('Clear FX','eraser','clear',0,red);end()
if(row.length!==32)throw Error()
function back(){key('Back Live','corner-up-left','page',0,mint)}
start()
back()
for(const [i,t] of ['¼×','½×','1×','2×','4×','8×'].entries())key(t,'timer','rate',i)
key('Follow QLC','link','follow',1,mint)
key('BPM −','minus','nudgeBpm',-1);key('BPM +','plus','nudgeBpm',1)
key('GM −','volume-1','nudgeGM',-5);key('GM +','volume-2','nudgeGM',5)
roll();foot();speed('rate');key('End roll','octagon','endPulse',0,red);end()
start()
back()
list('look','Atmos Vocal Break Build Impact Peak','cloud mic-vocal eclipse trending-up zap mountain',[0,1,2,3,4,5])
key('Undo','undo-2','undo')
key('AutoLoops','infinity','page',9,ice)
list('look','Cinema Minimal House Techno Festival Outro','film minus boxes sparkles party-popper sunset',[6,10,8,7,9,11])
key('Drop','arrow-down-to-line','drop')
foot();list('group','Spots PARs All','lamp-ceiling sun grid-2x2',[1,2,0]);key('Clear FX','eraser','clear',0,red);end()
for(let b=0;b<2;b++){
 start()
 back()
 for(let i=0;i<6;i++)row.push(pad(b*12+i))
 key('Release','undo-2','loopOff',0,gold)
 key(b?'Go to A':'Go to B','layers','loopBank',b,ice)
 for(let i=6;i<12;i++)row.push(pad(b*12+i))
 key('Stop loops','octagon','loopStop',0,red)
 foot();key('Half','chevrons-left','loopStep',-1,gold);key('Speed','gauge','loopRate',2,gold)
 key('Double','chevrons-right','loopStep',1,gold);key('Energy','flame','energy',0,mint)
 key('Hold','hand','loopMode',0,violet);key('Tap BPM','hand','tap',0,gold)
}
if(pages.some(r=>r.length!==32))throw Error('Incomplete page')
module.exports=pages
