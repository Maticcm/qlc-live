const {WebSocketServer}=require('../manual/node_modules/ws'),fs=require('fs'),assert=require('node:assert/strict')
const srv=new WebSocketServer({host:'127.0.0.1',port:0})
const [, ,appData,port]=process.argv
if(!appData||!port||port==='18495')throw Error('An isolated test port is required')
const dir='local.qlc.livexl.sdPlugin/',keys=require('./'+dir+'keys.json')
let child
srv.on('listening',()=>child=require('child_process').spawn(process.execPath,[appData+'/plugin.mjs','-port',srv.address().port,'-registerEvent','registerPlugin','-pluginUUID','test'],{stdio:'inherit',env:{...process.env,LOCALAPPDATA:appData}}))
const url='http://127.0.0.1:'+port+'/'+fs.readFileSync(appData+'/QLC DJ/live-session','utf8').trim()
const post=(...a)=>fetch(url,{method:'POST',body:JSON.stringify(a)}).then(r=>r.json())
const sleep=n=>new Promise(r=>setTimeout(r,n))
let timer=setTimeout(()=>{child.kill();process.exit(1)},22000)
srv.on('connection',w=>{
 const imgs=new Map(),titles=new Map(),alerts=[]
 const send=(event,i)=>w.send(JSON.stringify({event,context:String(i),payload:{settings:{key:i}}}))
 let sequence=0
 const drain=()=>new Promise((resolve,reject)=>{
  const id=String(++sequence)
  const ack=data=>{
   const {event,context}=JSON.parse(data)
   if(event!=='testDrained'||context!==id)return
   clearTimeout(deadline)
   w.off('message',ack)
   resolve()
  }
  const deadline=setTimeout(()=>{
   w.off('message',ack)
   reject(Error('XL queue did not drain within 500 ms'))
  },500)
  w.on('message',ack)
  send('testDrain',id)
 })
 const hit=async(...ix)=>{
  for(const i of ix){send('keyDown',i);if(i!==298)send('keyUp',i)}
  await drain()
  return post()
 }
 const verify=(i,code)=>assert(imgs.get(i).endsWith(fs.readFileSync(dir+'images/'+i+'-'+code+'.png').toString('base64')),i+' mode '+code)
 w.on('message',async d=>{
  const {event,context,payload}=JSON.parse(d)
  if(event==='setImage'&&!String(context).startsWith('nav'))imgs.set(+context,payload.image)
  if(event==='setTitle'&&!String(context).startsWith('nav'))titles.set(+context,payload.title)
  if(event==='showAlert')alerts.push(+context)
  if(event!=='registerPlugin')return
  try{
   const bindings=require('./'+dir+'bindings.cjs')
   function checkKeys(s){
    assert.equal(keys.length,352)
    keys.forEach((a,i)=>{
     if(a.k==='nav'){assert(a.x>=0&&a.x<10);return}
     const mode=bindings.status(s,a)
     assert(fs.existsSync(dir+'images/'+i+'-'+mode+'.png'),i+' missing '+mode)
     assert(Array.isArray(bindings.command(s,a,Date.now())))
    })
   }
   const stopped=await post()
   checkKeys(stopped)
   const hitKey=keys.findIndex(a=>a.k==='flash')
   assert(hitKey>=0)
   assert.equal(bindings.status(stopped,keys[hitKey]),'dim')
   assert.deepEqual(bindings.command({...stopped,live:true,black:true},keys[hitKey]),[])
   keys.forEach((a,i)=>{if(a.k!=='nav')send('willAppear',i)})
   for(let i=0;i<80&&imgs.size<275;i++)await sleep(40)
   assert.equal(imgs.size,275);assert.equal(titles.size,11)
   let t=await hit(25,90,76,138,91,73);assert.equal(t.live,true);checkKeys(t)
   assert.equal(t.lanes[0].a,'00eaff');assert.equal(t.lanes[4].a,'ff1733')
   assert.equal(t.lanes[0].motion,8);assert.equal(t.mask,112);verify(48,1);verify(40,0);verify(138,'dim')
   await post(['side','b'],['group',0]);await sleep(150)
   t=await hit(77,145,151,154,156);assert.equal(t.lanes[0].a,'00eaff');assert.equal(t.lanes[0].b,'1556ff')
   assert.equal(t.lanes[0].motion,10);assert.equal(t.lanes[0].travel,70);assert.equal(t.lanes[0].mrate,3)
   t=await hit(146,147,148,149);assert.equal(t.lanes[0].motion,12);assert.equal(t.lanes[0].mirror,1);assert.equal(t.lanes[4].mirror,0)
   t=await hit(20,22,22);assert.equal(t.division,2);verify(20,6)
   t=await hit(23);assert.equal(t.pulse,0)
   t=await hit(61);verify(40,3);verify(48,3);assert.equal(t.mute,255)
   t=await hit(61,208);assert.equal(t.recall,0);verify(208,1)
   t=await hit(214);assert(alerts.includes(214))
   t=await hit(200);assert.equal(t.show,61);checkKeys(t);verify(25,'faded')
   t=await hit(201);assert.equal(t.show,161);verify(25,'winson')
   t=await hit(24);assert.equal(t.show,0);assert.equal(t.live,false)
   const accented=await hit(25,hitKey)
   assert(accented.held.includes(9))
   assert(!(await hit(7)).held.includes(9))
   assert(!(await hit(hitKey)).held.includes(9))
   assert(!(await hit(7)).black)
   await fetch(url,{method:'POST',body:JSON.stringify({rev:0,actions:[['gate',2]]})})
   await sleep(100);verify(13,1)
   t=await hit(13);assert(!t.strobing);verify(13,'dim')
   t=await hit(13);assert(!t.strobing)
   console.log('XL cancel-only strobe key passed')
   t=await hit(297);assert.equal(t.loops[0],0);verify(297,1)
   await post(['side','a'],['loopColors',0]);await sleep(130);t=await hit(90,73);assert.deepEqual(t.loopPaint,[2,2,2,2,0,0,0,0])
   t=await hit(91,80);assert.deepEqual(t.loopPaint,[2,2,2,2,1,1,1,0])
   assert(t.loops.every(n=>n===0));verify(80,1)
   console.log('XL solid spots and paired PARs on running loop passed')
   for(const layout of [undefined,13]){
    let physical=-1
    const device='testXL'
    const press=(event,key)=>w.send(JSON.stringify({event,device,context:'nav'+key,payload:{settings:{key,layout}}}))
    const show=n=>{
     if(physical!==-1)for(let i=7;i<32;i++)press('willDisappear',physical*32+i)
     physical=n
     for(let i=7;i<32;i++)press('willAppear',physical*32+i)
    }
    const switchPage=d=>{const e=JSON.parse(d);if(e.event==='switchToProfile'&&e.device===device)show(e.payload.page)}
    w.on('message',switchPage)
    const key=async j=>{const i=physical*32+j;press('keyDown',i);press('keyUp',i);await sleep(130);return post()}
    show(0);await sleep(150)
    const snap=s=>[s.mask,s.loops,s.lanes,s.live,s.gm,s.bpm,s.rate,s.black,s.loopPaint]
    const before=snap(await post())
    for(const bank of [0,1]){
     assert.equal((await key(8)).page,9)
     assert.equal(physical,layout?9:0)
     if(bank)assert.equal((await key(16)).loopBank,1)
     const after=await key(8)
     assert.equal(after.page,0);assert.equal(physical,0);assert.deepEqual(snap(after),before)
    }
    for(const [j,n] of [[16,8],[29,7]]){
     assert.equal((await key(j)).page,n)
     assert.equal((await key(8)).page,0)
    }
    press('deviceDidDisconnect',0);w.off('message',switchPage)
    await post(['loopBank',0]);await sleep(100)
    console.log(layout?'10-page':'7-page','one-press return from both loop banks, Tempo and Presets passed')
   }
   await hit(92,318)
   t=await hit(298);assert.equal(t.loops[0],1)
   send('keyUp',298);await drain();assert.equal((await post()).loops[0],0)
   await hit(318)
   t=await hit(304);assert.equal(t.loopBank,1)
   t=await hit(316);assert.equal(t.loopRate,3)
   t=await hit(311);assert.equal(t.loops[0],-1)
   await post(['qlcBpm',132],['bpm',145])
   await sleep(115);t=await hit(239);assert.equal(t.bpm,132)
   await post(['qlcBpm',148]);await sleep(200)
   assert.equal(titles.get(31),'148');console.log('XL followed native BPM change to 148')
   await post(['qlcBpm',132])
   await hit(24)
   await post(['bpm',145]);await sleep(100)
   send('keyDown',31);await sleep(720);send('keyUp',31)
   assert.equal((await post()).bpm,132)
   console.log('AutoLoops, hold restore, Follow QLC+ and long press passed')
   await post(['simulateJog']);await sleep(180)
   assert.equal(titles.get(31),'133')
   const group=keys.findIndex(a=>a.k==='group'&&a.x===1)
   const dimmer=keys.findIndex(a=>a.k==='nudgeGM'&&a.x<0)
   assert(group>=0&&dimmer>=0)
   await hit(group,dimmer)
   const mc=await post(['simulateFeedback'])
   assert.deepEqual(mc.simulatedXLamps,[127,127,127,127,0,0,0,0])
   assert.equal(mc.simulatedXMotors[8][0]+128*mc.simulatedXMotors[8][1],Math.round(16383*mc.gm/100))
   console.log('MCU jog to XL tempo, XL group to MCU lamps and XL master to MCU motor passed')
   const tokenPath=appData+'/QLC DJ/live-session'
   await post(['bpm',132])
   fs.writeFileSync(tokenPath,'stale')
   await post(['bpm',135])
   await sleep(145);assert.equal(titles.get(31),'135')
   await post(['simulateRotate'])
   await sleep(180);assert.equal(titles.get(31),'');send('keyDown',25)
   await sleep(730);assert.equal(titles.get(31),'135');verify(24,1)
   console.log('Rotated token, reconnected and discarded offline press')
   console.log(imgs.size,'feedback images,',titles.size,'tempo displays, live, selection, color A/B, motion, speed, mute, pulse, cue and show controls passed on isolated mixer')
  }finally{clearTimeout(timer);w.close();srv.close()}
 })
})






