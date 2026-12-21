const {WebSocketServer}=require('../manual/node_modules/ws'),fs=require('fs'),assert=require('assert')
const srv=new WebSocketServer({host:'127.0.0.1',port:0})
let child
const dir='local.qlc.livexl.sdPlugin/',keys=require('./'+dir+'keys.json')
srv.on('listening',()=>child=require('child_process').spawn(process.execPath,[dir+'plugin.mjs','-port',srv.address().port,'-registerEvent','registerPlugin','-pluginUUID','test'],{stdio:'inherit'}))
const url='http://127.0.0.1:18495/'+fs.readFileSync(process.env.LOCALAPPDATA+'/QLC DJ/live-session','utf8').trim()
const post=(...a)=>fetch(url,{method:'POST',body:JSON.stringify(a)}).then(r=>r.json())
const sleep=n=>new Promise(r=>setTimeout(r,n))
let timer=setTimeout(()=>{child.kill();process.exit(1)},12000)
srv.on('connection',w=>{
 let imgs=new Map(),titles=new Map()
 const send=(event,i)=>w.send(JSON.stringify({event,context:String(i),payload:{settings:{key:i}}}))
 w.on('message',async d=>{
  const {event,context,payload}=JSON.parse(d)
  if(event==='setImage')imgs.set(+context,payload.image)
  if(event==='setTitle')titles.set(+context,payload.title)
  if(event!=='registerPlugin')return
  const s=await post()
  try{
   assert(!s.live&&!s.show)
   keys.forEach((a,i)=>{if(a.k!=='nav')send('willAppear',i)})
   await sleep(450);assert.equal(imgs.size,175);assert.equal(titles.size,7)
   for(let i of [82+8,76,91,73,109,137,135+20,156,20,21,23,24]){send('keyDown',i);await sleep(42)}
   await sleep(200);let t=await post()
   console.log(imgs.size,titles.size,t.mask,t.lanes[0].a,t.lanes[4].a,t.pulse,t.live)
   await post(['group',1]);await sleep(230)
   assert(imgs.get(40).endsWith(fs.readFileSync(dir+'images/40-1.png').toString('base64')))
   assert(imgs.get(48).endsWith(fs.readFileSync(dir+'images/48-0.png').toString('base64')))
   console.log('External feedback OK')
  }finally{await post(['restoreRig',s]);clearTimeout(timer);w.close();srv.close()}
 })
})
