import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {request} from 'node:http'
import bindings from './bindings.cjs'

const arg=n=>process.argv[process.argv.indexOf('-'+n)+1]
const keys=JSON.parse(readFileSync(new URL('./keys.json',import.meta.url)))
const deck=new WebSocket('ws://127.0.0.1:'+arg('port'))
const visible=new Map(),cache=new Map(),queue=[]
let state,token,busy=false,retry=0
function send(event,context,payload){
 if(deck.readyState===1)deck.send(JSON.stringify({event,context,payload}))
}
// Each XL gets a native page. Older seven-page profiles use two Home banks.
const surfaces=new Map()
function mapped(v){
 const d=surfaces.get(v.device)
 let i=v.i
 if(d && i<32 && state?.page>=d.pages)i=state.page*32+i
 return i>=288&&i<320&&state?.loopBank?i+32:i
}
function appeared(device,i,layout){
 if(!device)return
 const page=i>>5
 let d=surfaces.get(device)
 if(!d){
  d={pages:layout===13?10:layout===12?9:7,page:-1,expected:null}
  surfaces.set(device,d)
 }
 clearTimeout(d.hide);d.hide=null
 if(page===d.page)return
 d.page=page
 if(d.expected===page){d.expected=null;return}
 // One show event per key, but only the first event for a page is navigation.
 d.expected=null
 d.input=page
 update()
}
function follow(){
 if(!Number.isInteger(state?.page))return
 for(const [device,d] of surfaces){
  if(d.input!=null||d.hide||d.sent===state.pageSeq)continue
  d.sent=state.pageSeq
  const page=state.page>=d.pages?0:state.page
  if(page===d.page)continue
  d.expected=page
  deck.send(JSON.stringify({event:'switchToProfile',context:arg('pluginUUID'),device,
   payload:{profile:'QLC Live XL',page}}))
 }
}
function draw(context,v){
 const i=mapped(v)
 const a=keys[i],id=state?i+'-'+bindings.status(state,a):'offline'
 if(v.id!==id){
  if(!cache.has(id)){
   const data=readFileSync(new URL('./images/'+id+'.png',import.meta.url))
   cache.set(id,'data:image/png;base64,'+data.toString('base64'))
  }
  send('setImage',context,{target:0,image:cache.get(id)})
  v.id=id
 }
 if(['tap','select','smartGate'].includes(a.k)){
  const title=a.k==='tap'?(state?String(state.bpm):''):a.label
  if(title!==v.title){send('setTitle',context,{target:0,title});v.title=title}
 }
}
function post(actions){
 const data=JSON.stringify(actions)
 return new Promise((resolve,reject)=>{
  const q=request({host:'127.0.0.1',port:18495,path:'/'+token,method:'POST',headers:{'Content-Length':Buffer.byteLength(data)}},res=>{
   let r=''
   res.on('data',d=>r+=d)
   res.on('error',reject)
   res.on('end',()=>{
    try{
     const s=JSON.parse(r)
     if(!s||s.lanes?.length!==8||!Number.isFinite(s.bpm))throw Error('Missing console state')
     resolve(s)
    }catch(error){reject(error)}
   })
  })
  q.setTimeout(350,()=>q.destroy(Error('Console offline')))
  q.on('error',reject)
  q.end(data)
 })
}
// Serial requests keep a rapid sequence of presses in order. Never replay a key after reconnecting.
async function update(){
 if(busy||(!visible.size&&!queue.length)||Date.now()<retry)return
 busy=true
 try{
  token??=readFileSync(join(process.env.LOCALAPPDATA,'QLC DJ','live-session'),'utf8').trim()
  do{
   const next=queue.shift()
   const actions=next?.gateUp!=null?[['smartGate',['xl',next.gateUp]]]:next?.hold!=null?[['tempoHold',next.hold]]:next?.release?[[ 'loopUp',next.release ]]:next?bindings.command(state,next.a,next.time):[]
   if(next&&!actions.length){send('showAlert',next.context,{});continue}
   const pages=[]
   for(const d of surfaces.values())if(d.input!=null){
    pages.push(['page',d.input]);d.input=null
   }
   state=await post([...pages,...actions])
   follow()
   for(const [context,v] of visible)draw(context,v)
  }while(queue.length||[...surfaces.values()].some(d=>d.input!=null))
 }catch{
  for(const v of visible.values())clearTimeout(v.timer)
  state=token=null
  queue.length=0
  retry=Date.now()+550
  for(const [context,v] of visible)draw(context,v)
 }finally{busy=false}
}
deck.onopen=()=>deck.send(JSON.stringify({event:arg('registerEvent'),uuid:arg('pluginUUID')}))
deck.onmessage=({data})=>{
 const {context,event,payload,device}=JSON.parse(data)
 if(['keyUp','willDisappear','deviceDidDisconnect'].includes(event)){
  for(const [id,v] of visible)if(event==='deviceDidDisconnect'?v.device===device:id===context){
   clearTimeout(v.timer)
   if(v.gate){
    const tap=event==='keyUp'&&Date.now()-v.gate<350
    v.gate=0
    if(state){queue.push({gateUp:tap?0:-1,a:{k:'smartGate'}});update()}
   }
  }
  for(const [id,v] of visible)if(v.token&&(event==='deviceDidDisconnect'?v.device===device:id===context)){
   if(state)queue.push({release:v.token,a:{k:'loopUp'}})
   v.token=null;update()
  }
 }
 if(event==='deviceDidDisconnect'){
  surfaces.delete(device)
  for(const [id,v] of visible)if(v.device===device)visible.delete(id)
 }
 if(event==='willDisappear'){
  visible.delete(context)
  const d=surfaces.get(device)
  if(d&&![...visible.values()].some(v=>v.device===device))
   d.hide=setTimeout(()=>surfaces.delete(device),250)
 }
 if(event==='willAppear'||event==='didReceiveSettings'){
  const i=payload?.settings?.key
  if(!Number.isInteger(i)||!keys[i]||keys[i].k==='nav')return
  const v={device,i}
  visible.set(context,v)
  if(event==='willAppear')appeared(device,i,payload.settings.layout)
  if(state)draw(context,v)
  else update()
 }
 if(event==='keyDown'&&visible.has(context)){
  if(!state)return send('showAlert',context,{})
  const a={...keys[mapped(visible.get(context))]}
  if(a.k==='smartGate'){
   if(visible.get(context).gate)return
   visible.get(context).gate=Date.now()
  }
  if(['tap','pulseTap','nudgeBpm','follow'].includes(a.k)){
   const v=visible.get(context),hold=+(a.k==='pulseTap'&&!state.pulse)
   clearTimeout(v.timer)
   v.timer=setTimeout(()=>{
    if(state&&visible.get(context)===v){queue.push({hold,context,a});update()}
   },600)
  }
  if(a.k==='loop'){a.token='xl'+context;visible.get(context).token=a.token}
  if(a.k==='stop'||a.k==='black'){
   // An emergency action supersedes queued looks. Preserve queued emergency commands.
   for(let j=queue.length-1;j>=0;j--)if(!['stop','black'].includes(queue[j].a.k))queue.splice(j,1)
  }
  queue.push({a,time:Date.now(),context})
  update()
 }
}
deck.onclose=()=>process.exit()
setInterval(update,40)
