const {WebSocketServer}=require('../manual/node_modules/ws'),fs=require('fs'),assert=require('node:assert/strict')
const srv=new WebSocketServer({host:'127.0.0.1',port:0})
const dir='local.qlc.livexl.sdPlugin/'
const url='http://127.0.0.1:18495/'+fs.readFileSync(process.env.LOCALAPPDATA+'/QLC DJ/live-session','utf8').trim()
const post=(...a)=>fetch(url,{method:'POST',body:JSON.stringify(a)}).then(r=>r.json())
const sleep=n=>new Promise(r=>setTimeout(r,n))
let child
srv.on('listening',()=>child=require('child_process').spawn(process.execPath,[dir+'plugin.mjs','-port',srv.address().port,'-registerEvent','registerPlugin','-pluginUUID','test'],{stdio:'inherit'}))
srv.on('connection',w=>{
 let page=-1,count=0,layout=13,device='xl',title
 const send=(event,i)=>w.send(JSON.stringify({event,device,context:String(i),payload:{settings:{key:i,layout}}}))
 function show(p){
  if(page!==-1)for(let i=7;i<32;i++)send('willDisappear',page*32+i)
  page=p
  for(let i=7;i<32;i++)send('willAppear',page*32+i)
 }
 w.on('message',async d=>{
  const msg=JSON.parse(d)
  if(msg.event==='setTitle')title=msg.payload.title
  if(msg.event==='switchToProfile'){
   assert.equal(msg.payload.profile,'QLC Live XL')
   assert.equal(msg.device,device)
   count++;show(msg.payload.page)
  }
  if(msg.event!=='registerPlugin')return
  const snapshot=s=>[s.mask,s.lanes,s.loops,s.loopPaint,s.rate,s.black,s.live,s.show,s.gm,s.bank,s.pulse,s.mute,s.trim,s.recall]
  let start=await post()
  const check=async n=>{
   for(let i=0;i<35;i++){
    await sleep(20);const s=await post()
    if(s.page===n&&s.displayPage===n&&page===(layout===13||n<7?n:0)){
     assert.deepEqual(snapshot(s),snapshot(start));return
    }
   }
   throw Error('failed '+n+' physical '+page+' current '+(await post()).page)
  }
  try{
   show(0);await sleep(180);assert(title)
   for(let n of [1,2,3,4,5,6,7,8,9,0]){show(n);await check(n)}
   assert.equal(count,0)
   for(let n of [1,2,3,4,5,6,7,8,9,0]){await post(['page',n]);await check(n)}
   await sleep(120);assert.equal(count,10)
   console.log('Both directions, ten destinations, rendered VC ack, unchanged mix, BPM', title, 'switch commands',count)
   send('deviceDidDisconnect',0);page=-1;device='old';layout=undefined
   show(4);await check(4)
   await post(['page',7]);await check(7);await sleep(100)
   send('keyDown',8);await check(0);send('keyDown',8);await check(9);send('keyDown',8);await check(0)
   show(5);await check(5);show(0);await check(0)
   console.log('Legacy subpages and navigation OK')
  }finally{await post(['page',start.page]);w.close();srv.close()}
 })
})
