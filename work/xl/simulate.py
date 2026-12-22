from pathlib import Path
import asyncio, sys, time, tempfile
sys.path.insert(0,str(Path('../../outputs/Live').resolve()))
import mix, surface, wall
from types import SimpleNamespace
async def run():
 with tempfile.TemporaryDirectory(dir='.') as tmp:
  d=Path(tmp).resolve()
  mix.lastMix=d/'snapshot.json'
  mix.memory=d/'memory.json'
  mix.custom=d/'colors.json'
  wall.settings=d/'wall.json'
  m=mix.Mixer()
  unit=surface.Surface(SimpleNamespace(mix=m,ready=True))
  jog=[]
  mix.show_media=lambda _:{}  # Simulated transport, no WAV playback.
  m.s['mediaErrors']={}
  m.act('storeScene',0)
  act=m.act
  def edit(k,x=0):
   if k=='simulateJog':
    jog.append(asyncio.create_task(unit.input([176,60,1])))
   elif k=='simulateFeedback':
    unit.next_display=0
    unit.feedback(lambda message:None)
    m.s['simulatedXLamps']=[unit.sent['b',24+i][2] for i in range(8)]
    m.s['simulatedXMotors']=[unit.sent['m',i][1:] for i in range(9)]
   elif k=='simulateRotate':
    mix.key='secondSession'
    (d/'QLC DJ/live-session').write_text(mix.key)
   else:
    act(k,x)
    m.frame(time.monotonic())
  m.act=edit
  m.send=lambda k,v:m.event(10 if k==13 else k,0 if k==13 or k==10 and m.v[10] else v,time.monotonic(),m.send)
  srv=await asyncio.start_server(m.http,'127.0.0.1',0)
  async with srv:
   port=srv.sockets[0].getsockname()[1]
   assert port!=18495
   plugin='local.qlc.livexl.sdPlugin'
   text=(Path(plugin)/'plugin.mjs').read_text(encoding='utf-8-sig')
   assert 'port:18495' in text
   text=text.replace('port:18495','port:'+str(port)).replace("'./","'../"+plugin+"/")
   # Only the temporary simulator copy acknowledges a queue barrier.
   text+='''
deck.addEventListener('message',({data})=>{
 const {event,context}=JSON.parse(data)
 if(event!=='testDrain')return
 function check(){
  if(busy||queue.length)return setTimeout(check,2)
  send('testDrained',context,{})
 }
 check()
})
'''
   (d/'plugin.mjs').write_text(text)
   (d/'QLC DJ').mkdir()
   (d/'QLC DJ/live-session').write_text(mix.key)
   proc=await asyncio.create_subprocess_exec('node','simulate.cjs',str(d),str(port))
   assert not await proc.wait()
   assert jog
   await asyncio.gather(*jog)
asyncio.run(run())

