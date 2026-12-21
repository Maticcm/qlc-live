"""Start only the verified Live workspace. The Art-Net output belongs to QLC+."""
from mix import Mixer,defaults,P,cfg,slots
from surface import Surface,legacy
from local_qlc import APP,headers,initialize,STATE
import json,asyncio,time,socket,subprocess,urllib.request,sys,rtmidi,traceback
from websockets.asyncio.client import connect
from theme import theme,root
PORT=18490
URL='127.0.0.1:18490'
def busy(port=PORT):
 with socket.socket() as test:
  test.settimeout(.18)
  return not test.connect_ex(('127.0.0.1',port))
def subscribe():
 req=urllib.request.Request('http://'+URL+'/vc.json',headers=headers())
 with urllib.request.urlopen(req,timeout=4) as r:r.read()
class Session:
 def __init__(self,ws):
  self.ws=ws;self.mix=Mixer();self.values=self.mix.v;self.ready=False
  self.queue=asyncio.Queue();self.previous={};self.playing=0;self.probe=0;self.transport=0
 def action(self,k,value):self.queue.put_nowait(f'{k}|{value}');self.mix.push.set()
 async def command(self,k,value):
  if not self.ready:return False
  self.action(k,value);return True
 async def read(self,q):
  await self.ws.send('QLC+API|'+q)
  while True:
   msg=await asyncio.wait_for(self.ws.recv(),4)
   if msg.startswith('QLC+API|'+q.split('|')[0]+'|'):return msg
 async def init(self):
  widgets=(await self.read('getWidgetsList'))+'|'
  if not all(x in widgets for x in ('|10|LIVE|','|13|STOP ALL|','|14|BLACKOUT|')):raise SystemExit('Close the timecoded show before opening Live.')
  await asyncio.to_thread(subscribe)
  if not self.mix.preview:raise RuntimeError('Live requires the original loopback Art-Net workspace')
  await self.ws.send('13|255')
  await asyncio.sleep(.2)
  await self.ws.send('QLC+API|sdResetUniverse|1')
  for k in defaults:
   self.values[k]=int((await self.read('getWidgetStatus|'+str(k))).split('|')[3])
  self.values[14]=int((await self.read('getWidgetStatus|14')).split('|')[3])
  if self.mix.s['preferMicro'] and not self.values[14]:
   await self.ws.send('14|255')
   await asyncio.sleep(.2)
   self.values[14]=int((await self.read('getWidgetStatus|14')).split('|')[3])
  self.mix.send=self.action
  self.server=await asyncio.start_server(self.mix.http,"127.0.0.1",18495)
  self.ready=True
  self.mix.applyMaster()
  await self.ws.send("QLC+API|getWidgetsList")
 async def receive(self):
  async for msg in self.ws:
   p=msg.split('|')
   if p[:2]==['QLC+API','getFunctionStatus'] and self.probe:
    if p[-1]=='Stopped' and self.probe==self.playing==self.mix.s['show']:self.mix.act('stop')
    self.probe=0
   if p[:2]==['QLC+API','getChannelsValues'] and self.playing and self.mix.wall.begin and self.transport==self.mix.transport:
    self.mix.wall.external(p);continue
   if p[0]=='GM_VALUE':
    self.mix.reportMaster(int(p[1]),time.perf_counter())
    continue
   if p[:2]==['QLC+API','getWidgetsList'] and '|10|LIVE|' not in msg+'|':
    self.ready=False
    raise ConnectionError('Workspace changed')
   if len(p)>=3 and p[0].isdigit() and p[1] in ('SLIDER','BUTTON'):
    if p[0] in ('10','13','14'):self.previous.clear()
    self.mix.event(int(p[0]),int(p[2]),time.perf_counter(),self.action)
  raise ConnectionError('QLC+ closed')
 async def send(self):
  last=0;check=0;poll=0;settle=0
  while True:
   while not self.queue.empty():await self.ws.send(self.queue.get_nowait())
   now=time.perf_counter()
   if self.mix.changed and now-self.mix.changed>1.0:self.mix.saveMix()
   if now>check:
    # QLC+ can clear Simple Desk overrides without notifying the VC.
    # Reassert constant channels too, including zoom, edge and shutters.
    self.previous.clear()
    await self.ws.send('QLC+API|getWidgetsList');check=now+1.5
   target=self.mix.s['show']
   if target!=self.playing or (target and self.transport!=self.mix.transport):
    self.transport=self.mix.transport
    self.previous={};self.probe=0
    if self.playing:await self.ws.send(f'QLC+API|setFunctionStatus|{self.playing}|0')
    await self.ws.send('QLC+API|sdResetUniverse|1')
    self.mix.sentLevels=[0]*8
    self.mix.flash.clear()
    self.mix.light=[[0.]*4 for _ in range(8)]
    self.playing=target
    settle=now+.1 if target else 0
    continue
   if target:
    self.mix.tick(now)
    if settle:
     # Let QLC+ release the last sequence, but keep servicing stop and blackout.
     if now<settle:
      await asyncio.sleep(min(.005,settle-now));continue
     settle=0
     self.mix.wall.begin=now
     self.mix.wall.ext=0
     await self.ws.send(f'QLC+API|setFunctionStatus|{target}|1')
     poll=now+.8
    if now>=getattr(self,'channels',0):
     await self.ws.send('QLC+API|getChannelsValues|1|101|170');self.channels=now+.04
    if now>=poll:
     self.probe=target;poll=now+.4
     await self.ws.send(f'QLC+API|getFunctionStatus|{target}')
    await asyncio.sleep(.015);continue
   if self.mix.push.is_set() or now-last>=.024 or self.mix.s['pulse'] or self.mix.s['strobing']:
    self.mix.push.clear()
    frame=self.mix.frame(now)
    for address,value in frame.items():
     if self.previous.get(address)!=value:
      await self.ws.send(f'CH|{address}|{value}')
    self.previous=frame;last=now
   # Wait on a press or the next beat boundary, whichever comes first.
   m=self.mix
   delay=.024
   if m.s['pulse']:
    speed=2**m.s['division']
    phase=((m.beat-m.anchor)*speed)%1
    delay=min(.016,(1-phase)*60/(m.s['bpm']*speed))
   if m.s['strobing']:delay=min(delay,m.gateDelay())
   try:await asyncio.wait_for(m.push.wait(),max(.001,last+delay-time.perf_counter()))
   except asyncio.TimeoutError:pass
 async def playback(self):
  # Keep WASAPI and analysis outside the latency-sensitive DMX loop.
  s=self.mix.s
  while True:
   if not s['audioEnabled']:
    s.update(audioState='off',audioBpm=0)
    await asyncio.sleep(.3);continue
   child=None
   try:
    wall=self.mix.wall;rev=wall.rev;s.update(audioBpm=0,audioState='listening')
    args=[str(wall.c[k]) for k in ('device','pair','buffer','gain','norm')]+[wall.c['endpoint']]
    child=await asyncio.create_subprocess_exec(sys.executable,'-B','-X','utf8',str(P/'playback_tempo.py'),*args,
     stdout=asyncio.subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    while s['audioEnabled'] and rev==wall.rev:
     line=await asyncio.wait_for(child.stdout.readline(),6)
     if not line:raise OSError('Playback monitor closed')
     kind,_,value=line.decode('utf8','replace').strip().partition(' ')
     if kind=='analysis':wall.audio=json.loads(value)
     elif kind=='devices':wall.devices=json.loads(value);wall.catalog+=1
     elif kind=='device':s.update(audioDevice=value.replace(' [Loopback]',''),audioState='listening')
     elif kind=='tempo':
      bpm=float(value.split()[0])
      if 50<=bpm<=220:
       if abs(bpm-s['audioBpm'])>.55:s['audioBpm']=bpm
       s['audioState']='tracking'
     elif kind in ('idle','listening'):s['audioState']=kind
   except (OSError,ValueError,asyncio.TimeoutError):
    s.update(audioState='retry',audioBpm=0)
    await asyncio.sleep(2)
   finally:
    if child and child.returncode is None:
     child.kill()
     await child.wait()
 async def midi(self):
  while True:
   try:inp=rtmidi.MidiIn();out=rtmidi.MidiOut()
   except (RuntimeError,rtmidi.SystemError):
    await asyncio.sleep(2);continue
   unit=Surface(self)
   try:
    a=unit.port(inp);b=unit.port(out)
    if a and b:
     inp.open_port(a[0]);out.open_port(b[0]);check=0;self.mix.s["midi"]=True
     while True:
      for _ in range(64):
       m=inp.get_message()
       if m is None:break
       await unit.input(m[0])
      unit.feedback(out.send_message)
      if time.perf_counter()>check:
       if a[1] not in inp.get_ports() or b[1] not in out.get_ports():break
       check=time.perf_counter()+1
      await asyncio.sleep(.005)
   except (RuntimeError,rtmidi.SystemError,OSError):traceback.print_exc()
   finally:
    if self.mix.s["midi"]:unit.disconnect()
    self.mix.s["midi"]=False
    for device in (inp,out):
     try:device.close_port()
     except (RuntimeError,rtmidi.SystemError,OSError):pass
   await asyncio.sleep(1.5)
def check_patch(repair=True):
 # A native QLC+ save can omit the explicit unicast parameters. Put them
 # back only for the known loopback patch, before the application starts.
 import re,xml.etree.ElementTree as ET
 path=P/'Live.qxw'
 xml=path.read_text(encoding='utf8')
 root=ET.fromstring(xml)
 outputs=root.findall('.//{*}Output')
 fixtures={int(f.findtext('{*}ID')):(int(f.findtext('{*}Address')),int(f.findtext('{*}Channels')),f.findtext('{*}Universe')) for f in root.findall('.//{*}Engine/{*}Fixture')}
 expected={int(n):(address-1,28 if i<4 else 10,'0') for i,(n,address) in enumerate(zip(cfg['ids'],[161,225,257,193,121,101,111,131]))}
 expected[301]=(300,9,'0')
 laser=next((f for f in root.findall('.//{*}Engine/{*}Fixture') if f.findtext('{*}ID')=='301'),None)
 if len(outputs)!=1 or fixtures!=expected or laser is None or laser.findtext('{*}Model')!='Wookie series' or laser.findtext('{*}Mode')!='9 Channel (150G/200R/600B)':
  raise RuntimeError('Live requires the Spot patch and the center Wookie 200 R at 301')
 out=outputs[0];params=out.find('{*}PluginParameters')
 # A QLC+ Save during a performance can persist the temporary Micro line.
 # Restore only this known rig's route before launching any DMX process.
 uid=out.get('UID','')
 micro=out.get('Plugin')=='SoundSwitch Hardware' and uid.startswith('soundswitch:micro:') and uid.endswith(':dmx:1')
 local=(out.get('Plugin')=='ArtNet' and out.get('Name')=='127.0.0.1' and uid in ('','127.0.0.1') and
        (params is None or (params.get('outputIP','127.0.0.1')=='127.0.0.1' and params.get('outputUni','0')=='0')))
 if not local and not micro:raise RuntimeError('Unexpected Live output patch')
 if micro or params is None or not params.get('outputIP') or not uid:
  if not repair:raise RuntimeError('Live route needs repair. Close QLC+ and start Live normally first.')
  route='<Output Plugin="ArtNet" Name="127.0.0.1" UID="127.0.0.1" Line="0"><PluginParameters outputIP="127.0.0.1" outputUni="0" transmitMode="Full" UniverseChannels="512" /></Output>'
  repaired,n=re.subn(r'<Output\b[^>]*(?:/>|>.*?</Output>)',route,xml,count=1,flags=re.S)
  if not n:raise RuntimeError('Could not restore local Art-Net destination')
  ET.fromstring(repaired)
  temp=path.with_suffix('.tmp')
  temp.write_text(repaired,encoding='utf8')
  temp.replace(path)

async def run():
 attach='--attach' in sys.argv
 if busy(18495):raise RuntimeError('Controller port 18495 is occupied. Close the other console first.')
 running=busy()
 if running and not attach:raise RuntimeError('Port 18490 already in use. Close the other console first.')
 if attach and not running:raise RuntimeError('No QLC+ session on 18490. Start Live normally.')
 check_patch()
 if running:
  # Rebind to the existing VC token only for a matching runtime. The workspace
  # fingerprint is checked over the authenticated socket before doing anything.
  import mix
  mix.key=(STATE/'live-session').read_text().strip()
 else:
  subprocess.Popen([str(root/'qlcplus5.exe'),'--fullscreen','--no3d','--web-port',str(PORT),'--web-auth','--web-auth-file',str(initialize()),str(P/'Live.qxw')],cwd=root,env=theme(),stderr=open(STATE/"live.log","w"))
  for _ in range(90):
   if busy():break
   await asyncio.sleep(.22)
  else:raise RuntimeError('QLC+ did not open port 18490. Check live.log before restarting.')
  await asyncio.sleep(2)
 async with connect('ws://'+URL+'/qlcplusWS',additional_headers=headers(),proxy=None,ping_interval=None,close_timeout=1) as ws:
  session=Session(ws);await session.init()
  print('Live console ready. Close QLC+ to exit.',flush=True)
  try:await asyncio.gather(session.receive(),session.send(),session.midi(),session.playback(),session.mix.wall.run(session.mix))
  finally:
   session.mix.saveMix()
   if session.mix.wall.dirty:
    import wall
    try:wall.save(session.mix.wall.c)
    except OSError:pass
   session.server.close()
   # asyncio.run cancels remaining keep-alive readers. Waiting here deadlocks with a visible XL page.
   if session.ready:
    try:
     await ws.send('13|255')
     await ws.send('QLC+API|sdResetUniverse|1')
    except Exception:pass
if __name__=='__main__':
 with socket.socket() as guard:
  guard.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  try:guard.bind(('127.0.0.1',18494));guard.listen()
  except OSError:print('Live console is already active.');sys.exit(0)
  try:asyncio.run(run())
  except KeyboardInterrupt:pass
  except (ConnectionError,legacy.ConnectionClosed) as exc:print('QLC+ connection closed:',exc,flush=True)





