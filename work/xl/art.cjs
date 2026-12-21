const fs=require('fs'),{Resvg}=require('../manual/node_modules/@resvg/resvg-js'),pages=require('./layout.cjs')
const dir='local.qlc.livexl.sdPlugin',out='../../outputs/Stream Deck XL',font='C:/Windows/Fonts/segoeuib.ttf'
const face=require(require.resolve('fontkit',{paths:['../manual']})).openSync(font)
for(const d of [dir,dir+'/images',out])fs.mkdirSync(d,{recursive:true})
const write=(n,b)=>fs.writeFileSync(dir+'/'+n,b)
const png=(s,w)=>new Resvg(s,{font:{loadSystemFonts:false,fontFiles:[font]},fitTo:{mode:'width',value:w}}).render().asPng()
function icon(i,color,size=56,y=50){
 return fs.readFileSync('../manual/node_modules/lucide-static/icons/'+i+'.svg','utf8').replace(/^[\s\S]*?<svg/,'<svg x="'+(72-size/2)+'" y="'+(y-size/2)+'"').replace(/="24"/g,'="'+size+'"').replace('currentColor',color).replace('stroke-width="2"','stroke-width="1.8"')
}
const svg=(v,w=144,h=144)=>'<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">'+v+'</svg>'
function text(v,y,size,color){
 const width=face.layout(v).advanceWidth/face.unitsPerEm
 size=Math.min(size,Math.floor(128/width))
 return '<text x="72" y="'+y+'" font-family="Segoe UI" text-anchor="middle" font-weight="700" font-size="'+size+'" fill="'+color+'">'+v.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')+'</text>'
}
function formation(x,ink){
 const ends=[[45,63,81,99],[17,54,90,127],[60,68,76,84],[111,86,58,33],[72,72,72,72],null,[14,32,50,68],[76,94,112,130],[14,74,70,130]][x]
 if(!ends)return icon('arrow-up-from-line',ink,55,56)
 return ends.map((end,j)=>{
  const source=45+18*j
  return '<rect width="12" height="9" rx="2" x="'+(source-6)+'" y="24" fill="'+ink+'"/><path d="M'+source+' 38L'+end+' '+(x===8?84-10*j:84)+'" stroke="'+ink+'" stroke-width="4" stroke-linecap="round"/>'
 }).join('')
}
function band(x,ink){
 const h=[85,71,57,43,29,17][x]
 return '<path d="M22 44H126" stroke="'+ink+'" stroke-dasharray="5 6" stroke-width="3"/><path d="M18 45L122 '+h+'" stroke="'+ink+'" stroke-width="6" stroke-linecap="round"/><circle cx="18" cy="45" r="8" fill="'+ink+'"/>'
}
function path(x,ink,name){
 const d={1:'M25 51H59L47 39M59 51L47 63M119 51H85L97 39M85 51L97 63',10:'M34 37H109L96 24M109 37L96 50M34 69H109L96 56M109 69L96 82',11:'M33 30V53M59 38V61M85 46V69M111 54V77'}
 if(x===12)return '<ellipse cx="72" cy="53" rx="44" ry="20" stroke-width="5" stroke="'+ink+'" fill="none"/>'
 return d[x]?'<path d="'+d[x]+'" stroke="'+ink+'" stroke-width="'+(x===11?10:5)+'" stroke-linecap="round" stroke-linejoin="round" fill="none"/>':icon(name,ink,55,54)
}
const rates=['¼×','½×','1×','2×','4×','8×']
function tile(a,mode=0,preview=false){
 let {k,label,tone,pair,x}=a,nav=k==='nav'||k==='page',accent='#'+tone,off=mode==='dim'||mode==='empty'
 const gm=String(mode).startsWith('gm'),playing=mode==='faded'||mode==='winson',link=String(mode).startsWith('link')
 let on=mode===1||mode===3&&['recallScene','select'].includes(k)||k==='pulseTap'&&mode>=2||gm
 if(k==='page'&&x===0)on=true
 if(k==='smartGate'&&mode==='locked'){on=true;label='Locked'}
 if(k==='stop'&&on){label='Stopped';on=false;accent='#a2afbf'}
 if(k==='live'&&playing){accent=mode==='faded'?'#67e3f6':'#b59aff';label='Go live'}
 const fg=on?'#080f19':'#f6f8ff',ink=on?fg:accent
 let bg=on?(['color','pair'].includes(k)?'#e6edf4':accent):nav?'#192537':k==='black'||k==='stop'||k==='stopShow'?'#37141d':'#101722'
 let s='<rect width="144" height="144" rx="12" fill="'+bg+'"/><g opacity="'+(off?.40:1)+'">'
 if(k!=='tap')s+='<rect x="12" width="120" y="6" height="4" rx="2" fill="'+(k==='color'?fg:ink)+'"/>'
 if(on&&!nav)s+='<path d="M110 24l7 7 14-15" stroke="'+fg+'" fill="none" stroke-width="5"/>'
 if(mode==='pending')s+=icon('clock','#ffbe58',55,54)
 else if(k==='loopBank')s+=text(x?'B':'A',75,58,ink)
 else if(k==='energy')s+=text(({custom:'User',low:'55%',mid:'75%',high:'100%'})[mode]||'90%',69,40,ink)
 else if(k==='color'||pair){
  for(let i=0;i<2;i++)s+='<rect x="'+(24+48*i)+'" y="36" width="48" height="48" fill="#'+(pair?pair[i]:tone)+'"/>'
  if(tone==='ffffff')s+='<rect x="24" y="36" width="96" height="48" fill="none" stroke="#8293a5" stroke-width="2"/>'
 }else if(k==='tap'){
  if(preview)s+=text('126',47,40,ink)
  s+='<rect x="25" width="94" y="68" height="4" rx="2" fill="'+ink+'"/>'
 }else if(k==='aim')s+=formation(x,ink)
 else if(k==='zone')s+=band(x,ink)
 else if(k==='motion')s+=path(x,ink,a.icon)
 else if(k==='select'&&mode>=2)s+='<rect x="11" y="38" width="122" height="44" fill="#d33550" rx="6"/>'+text('MUTED',69,25,'white')
 else if(mode==='mixed')s+=text('MIX',70,42,ink)
 else if(k==='live'&&playing)s+=text(mode.toUpperCase(),67,32,ink)
 else if(gm){
  const n=Number(mode.slice(2))
  s+=icon('radio',ink,44,47)
  for(let i=0;i<10;i++)s+='<rect x="'+(18+11*i)+'" y="78" width="8" height="9" rx="2" fill="'+ink+'" opacity="'+(i<n?1:.2)+'"/>'
  if(!n)label='GM  0%'
 }else if(k==='recallScene'&&mode==='empty')s+=text('EMPTY',66,25,ink)
 else if(k==='recallScene'&&mode>=2){
  const split=a.name.split(' ');s+=text(split.shift().toUpperCase(),52,24,ink)+text(split.join(' ').toUpperCase(),82,24,ink)
 }else if(k==='size'&&String(mode).startsWith('size'))s+=text(Number(mode.slice(4))*10+'%',69,44,ink)
 else if(link){s+=text(rates[+mode.slice(4)],68,44,ink);label='Linked'}
 else if(mode>=2)s+=text((k==='cycle'?['A','B','Pairs','Wave','Drift']:rates)[mode-2],70,44,ink)
 else s+=icon(a.icon,ink,nav?49:55,54)
 s+=text(label.toUpperCase(),122,26,fg)
 return svg(s+'</g>')
}
for(const [n,w] of Object.entries({plugin:256,action:20,category:28,offline:72})){
 for(const r of [1,2])write('images/'+n+(r==2?'@2x':'')+'.png',png(n==='offline'?tile({label:'Open Live',icon:'unplug',tone:'ffb444'}):svg((n==='plugin'?'<rect width="144" height="144" rx="26" fill="#112134"/>':'')+icon('audio-lines',n==='plugin'?'#56e7bc':'white',115,72)),w*r))
}
const keys=pages.flat()
write('keys.json',JSON.stringify(keys))
const eleven=Array.from({length:11},(_,n)=>n)
const modes={smartGate:['locked'],loop:['pending'],energy:['custom','low','mid','high'],loopRate:[2,3,4,5,6],speed:[2,3,4,5,6,7,'mixed',...rates.map((_,n)=>'link'+n)],cycle:[2,3,4,5,6,'mixed'],pulseTap:[2,3,4,5,6,7],live:['faded','winson',...eleven.map(n=>'gm'+n)],size:eleven.map(n=>'size'+n),select:[2,3],recallScene:[2,3,'empty'],mute:['mixed']}
let sheet=''
for(let [i,a] of keys.entries()){
 for(let j of [0,1,'dim',...(modes[a.k]||[])])write('images/'+i+'-'+j+'.png',png(tile(a,j),144))
 const selected=((a.k==='nav'||a.k==='page')&&a.x===Math.floor(i/32))||a.k==='select'&&a.x<4||a.k==='group'&&a.x===1||a.k==='color'&&a.label==='Cyan'||a.k==='motion'&&a.x===5||a.k==='aim'&&a.x===1||a.k==='beat'&&a.x===2
 let mode=({loopRate:4,loopBank:1,live:'gm8',speed:a.x==='rate'?4:'link2',cycle:2,recallScene:a.name?2:'empty',size:a.x<0?'size5':'size7',stopShow:'dim',undo:'dim',pulseTap:Math.floor(i/32)===5?5:0})[a.k]??+selected
 const art=tile(a,mode,true)
 sheet+='<g transform="translate('+((i%8)*155+10)+' '+(Math.floor(i/8)%4*155+10)+')"><image width="144" height="144" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/png;base64,'+png(art,144).toString('base64')+'"/></g>'
 if(i%32===31){const page=svg('<rect width="1250" height="630" fill="#05090f"/>'+sheet,1250,630)
 fs.writeFileSync(out+'/'+['Home','Fixtures','Colors','Positions','Movement','Rhythm','Shows','Tempo','Presets','AutoLoops','AutoLoops-B'][Math.floor(i/32)]+'.png',png(page,1000));sheet=''}
}
fs.copyFileSync('../manual/node_modules/lucide-static/LICENSE',dir+'/Lucide.txt')

