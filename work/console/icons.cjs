const fs=require('fs'),{Resvg}=require('../manual/node_modules/@resvg/resvg-js')
const dst='outputs/Live/Glyphs/',dep='work/manual/node_modules/lucide-static/'
for(const name of 'layout-dashboard sliders-vertical palette crosshair orbit audio-lines clapperboard gauge layers infinity power square circle-play hand refresh-cw chevrons-right chevrons-left zap flash-light sun drum audio-waveform pause octagon arrow-down-to-line play skip-forward mic-vocal eclipse trending-up mountain cloud film boxes house sparkles minus sunset mouse-pointer-2 focus move-horizontal circle-stop circle-pause chevron-right lightbulb lamp-ceiling filter radio activity disc-3 grid-2x2 rotate-ccw timer list-music scan-line check move-vertical waves wind'.split(' ')){
 const f=dep+'icons/'+name+'.svg';if(!fs.existsSync(f)){console.log(name);continue}
 const s=fs.readFileSync(f,'utf8').replaceAll('currentColor','#f3f5f8').replace('stroke-width="2"','stroke-width="1.75"')
 fs.writeFileSync(dst+name+'.png',new Resvg(s,{fitTo:{mode:'width',value:72}}).render().asPng())
}
fs.copyFileSync(dep+'LICENSE',dst+'/'+'LICENSE.txt')
