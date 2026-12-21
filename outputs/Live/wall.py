"""Mirror the resolved desk. No GL, audio capture or blocking IPC in the lighting loop."""
import asyncio, json, math, os, secrets, socket, subprocess, sys, time, traceback
from pathlib import Path
from collections import deque
P=Path(__file__).resolve().parent
cache=P/'WallCache'
settings=P/'wall-settings.json'
# name, energy interval, optimum tempo, preferred section, style
library=[
 ('Transit',3,5,142,'drop','tunnel'),('Meridian',1,3,108,'break','grid'),('Echo',2,5,126,'build','rings'),
 ('Prism',2,4,126,'groove','solid'),('Portico',2,5,140,'build','architecture'),('Facet',1,4,112,'break','polygon'),
 ('Tide',1,3,100,'break','flow'),('Silk',1,4,115,'groove','wave'),('Kepler',2,4,124,'groove','orbit'),
 ('Warp',3,5,154,'build','stars'),('Ignition',4,5,145,'drop','burst'),('Dunes',1,4,118,'break','terrain'),
 ('Mercury',1,4,112,'break','metal'),('Skein',1,4,122,'groove','ribbons'),('Phase',3,5,146,'build','moire'),
 ('Gyroid',2,4,128,'groove','surface'),('Halo',1,3,102,'break','sculpture'),('Contour',3,5,139,'drop','mesh'),
 ('Trace',1,3,104,'break','scope'),('Corona',2,5,128,'build','waveform'),('Vectors',2,4,124,'groove','stereo'),
 ('Fault',2,5,136,'drop','spectrum'),('Ion',2,5,139,'drop','dust')]
library.extend([
 ('Monolith',2,5,132,'groove','architecture'),('Gravity',3,5,144,'build','dust'),
 ('Quicksilver',1,4,112,'break','metal'),('Andromeda',1,4,116,'groove','stars'),
 ('Fracture',3,5,142,'drop','solid'),('Nave',2,5,128,'groove','light'),
 ('Fold',2,5,140,'build','surface'),('Horizon',1,5,126,'build','portal'),
 ('Marquee',1,5,120,'manual','type'),('Solstice',1,4,108,'break','sunset')])
# AutoLoop name, scene sequence by original phrase, entrance, choreography.
# Only slow multi-bar developments change material inside a loop.
scores=[
 ('Crossfire',[29],3,'cross'), ('Ricochet',[27],5,'bounce'), ('Domino',[23],2,'step'),
 ('Tornado',[26],8,'orbit'), ('Overdrive',[23,23,29,29],4,'rush'), ('Collision',[27],3,'impact'),
 ('Ping Pong',[28],2,'bounce'), ('Polyrhythm',[29],9,'cross'), ('Reactor',[24],4,'charge'),
 ('Drop Attack',[24],7,'impact'), ('Duality',[25],9,'cross'), ('Final Boss',[23,23,29,29,24,24,24,24],3,'charge'),
 ('Sidechain',[30],0,'pump'), ('Gallows',[23],3,'step'), ('Velvet Rope',[32],9,'orbit'),
 ('Stairwell',[28],2,'step'), ('Backspin',[25],8,'orbit'), ('Heatwave',[32],8,'wave'),
 ('Cut Glass',[27],7,'cross'), ('Aftershock',[30],4,'impact'), ('Slipstream',[26],2,'rush'),
 ('Switchback',[29],2,'bounce'), ('Cathedral',[28],3,'lift'), ('Last Train',[32,32,26,26,30,30,23,23],4,'rush')]
# Launch-relative seconds from the two native workspaces. Scene, transition, fade ms.
# Faded opens the iris to a landscape. WINSON interrupts the architecture with a bare piano interlude.
show_cues={
 61:((0,26,0,1100),(32.126,30,3,2000),(54.793,29,7,100),(76.126,28,2,670),
     (97.459,25,0,1850),(118.793,26,9,1800),(140.125,30,3,1350),
     (152.126,32,7,100),(173.459,29,4,670),(194.793,26,0,2300)),
 161:((0,25,0,900),(24.798,28,3,1160),(49.570,27,4,750),(60.160,24,1,640),
      (65.056,23,7,100),(77.443,29,2,385),(86.720,26,0,1260),(101.446,25,9,1150),
      (114.600,28,3,900),(139.390,32,0,1400),(151.760,24,4,640),(161.040,27,3,350),
      (164.153,23,7,100),(173.440,29,2,390),(182.730,28,3,500),(188.930,32,0,1400))
}
trans=['Dissolve','Through black','Wipe','Iris','Zoom','Disperse','Defocus','Beat cut','Refraction','Colour match']
# gain / scale / velocity / camera / attack ms / release ms
maps=dict(pulse=[23,10,9,3,20,112],chase=[8,1,16,1,35,135],sweep=[0,0,9,0,95,210],
          build=[9,5,50,5,260,650],drop=[19,18,60,8,24,470],accent=[12,2,4,2,25,170],
          strobe=[12,0,0,0,40,130],bass=[6,4,5,1,34,170],treble=[4,0,6,0,50,160],
          colour=[0,0,0,0,22,92],dimmer=[45,0,0,0,40,120],laser=[5,0,7,0,55,180],scatter=[6,1,12,1,30,165])
defaults=dict(enabled=1,black=0,auto=1,hold=0,freeze=0,live=25,cue=23,transition=0,duration=1600,master=71,
 ceiling=82,overall=100,speed=100,contrast=100,complexity=63,scale=100,rotation=0,camera=46,sync=80,follow=1,
 tint=85,direction=75,regionL=15,regionR=112,primary='57ddff',secondary='7961ff',sensitivity=78,bass=75,high=52,
 beat=38,residence=32,bias=0,style=0,echo=0,headline="DANCE",edition=1,delay=0,device=-1,endpoint="",pair=0,gain=0,buffer=2048,norm=1,quality=100,
 display=0,mode=0,width=1920,height=1080,left=0,top=0,fit=100,cropX=0,cropY=0,flipX=0,flipY=0,turn=0,safe=0,
 pattern=0,spout=0,linkLoops=1,bindings=[-1]*len(scores),fav=[],mapping=maps)
limits={'ceiling':(0,87),'live':(0,len(library)-1),'cue':(0,len(library)-1),'transition':(0,9),'duration':(100,8000),'speed':(0,250),'contrast':(50,180),
 'scale':(25,240),'rotation':(-180,180),'residence':(12,240),'bias':(-2,2),'style':(0,4),'delay':(-120,500),
 'device':(-1,65535),'pair':(0,127),'gain':(-30,24),'buffer':(1024,8192),'width':(128,7680),'height':(64,4320),
 'left':(-20000,20000),'top':(-15000,15000),'fit':(25,300),'cropX':(0,45),'cropY':(0,45),'safe':(0,40),
 'turn':(0,3),'mode':(0,2),'quality':(35,100),'pattern':(0,3),'regionL':(1,255),'regionR':(1,255),'display':(0,32)}
for k in 'enabled black auto hold freeze follow echo norm flipX flipY spout linkLoops'.split():limits[k]=(0,1)
def clamp(v,a,b):return max(a,min(b,v))
def save(data):
 tmp=settings.with_suffix('.tmp')
 tmp.write_text(json.dumps(data,indent=2));tmp.replace(settings)
def log(kind,msg):
 try:
  with (P/'wall-events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(at=time.time(),kind=kind,message=str(msg)))+'\n')
 except OSError:pass

class Wall:
 def __init__(self):
  self.c=json.loads(json.dumps(defaults))
  if settings.exists():
   try:
    data=json.loads(settings.read_text(encoding='utf-8-sig'))
    if not isinstance(data,dict):raise ValueError('Expected a settings object')
    for k,v in data.items():
     if k not in defaults or type(v)!=type(defaults[k]):continue
     if k=='mapping':
      for key,row in v.items():
       if key in maps and isinstance(row,list) and len(row)==6 and all(type(x)==int and 0<=x<=(100 if i<4 else 2000) for i,x in enumerate(row)):
        self.c[k][key]=row
      continue
     if k=='bindings' and (len(v)!=len(scores) or any(type(x)!=int or not -1<=x<len(library) for x in v)):continue
     if k=='fav':v=[x for x in v if type(x)==int and x in range(len(library))]
     if k in ('primary','secondary') and (len(v)!=6 or any(x not in 'abcdefABCDEF0123456789' for x in v)):continue
     if isinstance(v,int) and not limits.get(k,(0,100))[0]<=v<=limits.get(k,(0,100))[1]:continue
     self.c[k]=v
   except (ValueError,OSError) as e:log('restore',e)
  migrate=False
  if self.c['edition']==1 and settings.exists():
   try:
    if 'edition' not in json.loads(settings.read_text()):
     self.c.update(live=25,cue=23);migrate=True
   except (TypeError,ValueError,OSError):pass
  self.countEpoch=None;self.c.update(mode=0,pattern=0,spout=0,freeze=0,hold=0)
  self.c['mapping']={**json.loads(json.dumps(maps)),**self.c['mapping']}
  self.status={};self.catalog=0;self.devices=[];self.audio={};self.dirty=time.perf_counter() if migrate else 0;self.seen=0;self.poll=0;self.rev=0
  self.song=None;self.showing=False;self.link=None;self.returning=False;self.queued=-1;self.linkSince=0
  self.events=deque(maxlen=18);self.ext=0;self.begin=0;self.history=[];self.take=0;self.pending=-1;self.due=0
  self.lanes=[[0]*9 for i in range(8)];self.cut=0
  self.lastRise=[-10]*8;self.previous=[0]*8;self.base=[0]*8;self.restart=False;self.idle=False
 def stamp(self,k,x=1):
  self.events.append([time.perf_counter(),k,x])
 def change(self,k,v,beat,bpm):
  c=self.c;now=time.perf_counter()
  if not isinstance(k,str):return
  if k=='bind':
   if not isinstance(v,list) or len(v)!=2 or not all(type(x)==int for x in v):return
  elif k=='map':
   if not isinstance(v,list) or len(v)!=3 or not isinstance(v[0],str) or type(v[1])!=int or not isinstance(v[2],(int,float)) or not -1e9<v[2]<1e9:return
  elif k in ('primary','secondary','headline'):
   if not isinstance(v,str):return
  elif k in ('star','pick'):
   if type(v)!=int or not 0<=v<len(library):return
  elif isinstance(c.get(k),int) and (not isinstance(v,(int,float)) or not -1e9<v<1e9):return
  if getattr(self,'showclock',None) is not None:
   beat=self.showclock;bpm=self.showrate
  if k=='restart':self.c.update(mode=0,pattern=0,spout=0);self.restart=True;self.idle=False;return
  if k=='headline':
   c[k]=''.join(x for x in str(v) if x.isprintable()).strip()[:18] or 'DANCE'
   self.stamp('title')
  elif k=='countdown':
   if c['hold'] or c['freeze']:return
   c['cue']=31;self.change('go',0,beat,bpm);self.countEpoch=math.ceil(beat+.015);self.due=now+(self.countEpoch-beat)*60/bpm
  elif k=='bind':
   i,n=v
   if i in range(len(scores)) and -1<=n<len(library):c['bindings'][i]=int(n)
  elif k=='star':
   if v in c['fav']:c['fav'].remove(v)
   elif v in range(len(library)):c['fav'].append(v)
  elif k=='map':
   name,i,val=v
   if name not in maps or i not in range(6):return
   c['mapping'][name][i]=clamp(int(val),0,100 if i<4 else 2000)
  elif k in ('go','prev','next','pick'):
   if c['freeze'] or c['hold']:return
   manual=k!='pick'
   if not manual and (self.showing or not c['auto'] or self.pending!=-1 or self.link):return
   if manual and self.link:
    c['linkLoops']=0
   target=v if not manual else c['cue']
   if k in ('prev','next'):
    base=self.link['id'] if self.link else self.song[1] if self.song else c['live'];lo,hi=(23,len(library)) if base>=23 else (0,23)
    target=lo+(base-lo+(1 if k=='next' else -1))%(hi-lo)
   if manual:c['auto']=0;self.countEpoch=None
   self.pending=target
   quantum=4 if not manual and self.audio.get('phaseQ',0)>.55 and getattr(self,'showclock',None) is not None else 1
   self.due=now+((math.ceil(beat/quantum)*quantum-beat)*60/bpm if c['transition']==7 or not manual else 0)
  elif k in ('primary','secondary'):
   if len(v)!=6 or not all(a in 'abcdefABCDEF0123456789' for a in v):return
   c[k]=v;c['follow']=0
  elif k in c and isinstance(c[k],int) and k!='live':
   c[k]=clamp(int(v),*limits.get(k,(0,100)))
   if k in ('hold','freeze','auto'):self.pending=-1
   if k=='enabled' and v and self.idle:self.idle=False;self.restart=True
   if k=='device':
    c['pair']=0
    c['endpoint']=next((d[1] for d in self.devices if d[0]==c[k]),'')
   if k in ('device','pair','buffer','gain','norm'):self.rev+=1;self.audio={}
   if k=='mode' and self.idle:self.restart=True;self.idle=False
  else:return
  self.dirty=now
 def external(self,p):
  try:
   d={int(p[i]):int(p[i+1]) for i in range(2,len(p)-3,4)}
   self.dm=[[d[a],255-d[a+8],255-d[a+10],255-d[a+9]] if a>150 else [d[a+i] for i in range(4)] for a in (161,225,257,193,121,101,111,131)]
   self.pan=[[(d[a+1]*256+d[a+2])/65536*540-180,45-(d[a+3]*256+d[a+4])/65536*270] for a in (161,225,257,193)]
   self.ext=time.perf_counter()
  except (KeyError,ValueError,IndexError):pass
 def visualFor(self,i,part=0):
  n=self.c['bindings'][i]
  seq=scores[i][1]
  return n if n>=0 else seq[part%len(seq)]
 def followLoops(self,m,t,live):
  s=m.s;c=self.c
  queue=[x for x in m.auto.pending if x] if live and c['linkLoops'] else []
  queue.extend(x for _,x in m.auto.holds.values() if live and c['linkLoops'] and x[1]>m.beat)
  self.queued=self.visualFor(min(queue,key=lambda p:(p[1],-p[2]))[0]) if queue else -1
  if c['freeze'] or c['hold'] or s['frozen']:return
  # The most recent resolved launch owns the wall. Other groups still contribute spatial colour and level.
  top=max((item for item in m.auto.prev if item),key=lambda p:p[2],default=None) if live and c['linkLoops'] else None
  if not top:
   # GO takes ownership at the queued beat. Keep the current picture until then.
   if self.link and live and self.pending>=0 and t<self.due:return
   if self.link:
    self.take=t;self.returning=True;self.link=None
   return
  i,_,serial=top
  ids=[j for j,x in enumerate(m.auto.prev) if x==top and m.auto.wallNotes[j] is not None]
  if not ids:return
  name,seq,cut,gesture=scores[i]
  b,amp,bar,part,reverse,size=m.auto.wallNotes[ids[0]]
  scene=self.visualFor(i,part)
  if not self.link or self.link['serial']!=serial or self.link['id']!=scene:
   self.take=t;self.linkSince=t;self.returning=False;self.pending=-1;self.stamp('loopScene',i)
  gain=s['loopEnergy']*.01
  notes=[m.auto.wallNotes[j][1]*gain if j in ids else 0 for j in range(8)]
  self.link=dict(id=scene,name=name,index=i,serial=serial,beat=b,part=part,bar=bar,bars=s['loopBars'][i],
   gesture=gesture,age=t-self.linkSince,sign=-1 if reverse else 1,size=size*s['loopSize']*.01,
   energy=gain,notes=notes,cut=cut)
 def score_show(self,show,elapsed,t):
  c=self.c
  self.showing=bool(show)
  if not show:
   if self.song:
    self.song=None;self.take=t;self.returning=True
   return
  if not c['auto'] or c['hold'] or c['freeze']:return
  cues=show_cues[show]
  index=next(i for i in reversed(range(len(cues))) if elapsed>=cues[i][0])
  _,scene,transition,duration=cues[index]
  next_scene=cues[index+1][1] if index+1<len(cues) else c['live']
  cue=(show,scene,transition,duration,next_scene)
  if self.song!=cue:
   self.song=cue;self.take=t;self.returning=False;self.pending=-1
 def fresh(self,t):
  return self.begin>0 and self.ext>=self.begin and 0<=t-self.ext<.45
 def song_clock(self,show,t):
  bpm,zero=(90,.126) if show==61 else (155,.024)
  return bpm,(t-self.begin-zero)*bpm/60 if self.begin else 0.
 def packet(self,m,t):
  c=self.c;s=m.s
  show=bool(s['show']);valid=show and self.fresh(t)
  bpm=s['bpm'];beat=m.beat+(t-m.last)*bpm/60
  elapsed=t-self.begin if show and self.begin else 0
  if show:
   bpm,beat=self.song_clock(s['show'],t)
  self.showrate=bpm;self.showclock=beat if show else None
  live=bool(m.armed and m.v[10]) and not show
  self.followLoops(m,t,live)
  self.score_show(s['show'],max(0.,elapsed),t)
  if self.pending>=0 and t>=self.due and not (c['hold'] or c['freeze'] or s['frozen']):
   n=self.pending;self.pending=-1
   if self.song:self.song=None;self.returning=False;self.take=t
   if n!=c['live']:
    self.history=([c['live']]+[j for j in self.history if j!=c['live']])[:8]
    c['live']=n;self.returning=False;self.take=t;self.stamp('take',n);self.dirty=t
  light=self.dm if valid else [[self.base[i] if s['strobing'] else m.sentLevels[i],*map(round,row[1:])] for i,row in enumerate(m.light)]
  if show and not valid:light=[[0]*4]*8
  if self.song:c=dict(c,live=self.song[1],transition=self.song[2],duration=self.song[3])
  elif self.link:c=dict(c,live=self.link['id'],transition=self.link['cut'],duration=s['loopFade'])
  elif self.returning:c=dict(c,transition=0,duration=max(100,s['loopRelease']))
  if self.countEpoch is not None and c['live']==31:c=dict(c,transition=7)
  a=self.audio if s['audioEnabled'] and t-self.audio.get('t',-10)<.45 else {}
  count=0
  if self.countEpoch is not None and c['live']==31 and beat>=self.countEpoch:
   count=clamp(8-math.floor(beat-self.countEpoch),0,8)
   if not count:self.countEpoch=None;self.stamp('title')
  return dict(t=t,c=c,live=live,score=self.link,countdown=count,hz=s['hz'],gateTime=m.last,black=bool(m.v[14] or self.cut>t or (show and not valid)),freeze=s['frozen'],
   clock=beat,bpm=bpm,elapsed=elapsed,tempo=s['audioBpm'],tracking=s['audioState']=='tracking',
   loops=s['loops'],loopClock=m.auto.clock,loopRate=s['loopRate'],direction=s['loopReverse'],rate=s['rate'],mask=s['mask'],
   gm=m.v[15]/255,show=s['show'],songNext=self.song[4] if self.song and c['auto'] else None,lanes=self.lanes,light=light,aim=self.pan if valid else m.aim,
   pulse=s['pulse'],roll=(m.beat-m.anchor)*2**s['division'],crest=s['pulseGlow'],division=s['division'],
   gate=s['strobing'],gateMask=m.gateMask,gatePhase=m.gatePhase,depth=s['strobeDepth'],laser=s['laserOn'],hit=bool(m.flash),
   events=list(self.events),audio=a,take=self.take,history=self.history,waiting=self.pending,ui=t-self.poll<.45)
 def ui(self,compact=False,known=-1):
  t=time.perf_counter();self.poll=t
  snapshot=dict(c=self.c,stats=self.status if t-self.seen<1 else {},history=self.history,pending=self.pending,queued=self.queued)
  if not compact or known!=self.catalog:
   snapshot.update(defaults=[l[1] for l in scores],devices=self.devices,names=[l[0] for l in library],levels=[l[1:3] for l in library],trans=trans,known=self.catalog)
  a=self.audio if t-self.audio.get('t',-10)<.5 else {}
  if compact and a:
   # The two monitor textures have their own transport. Send only the scope samples the UI draws.
   a={k:v for k,v in a.items() if k not in ('right','t','phase','drop','build','section','onset','kick')}
   a['spec']=a['spec'][::3]
  snapshot['audio']=a
  return snapshot
 async def run(self,m):
  failures=0
  while True:
   proc=None;self.restart=False
   try:
    cache.mkdir(exist_ok=True)
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
     sock.bind(('127.0.0.1',0));sock.setblocking(False)
     token=secrets.token_hex(16);addr=None
     with (P/'wall-render.log').open('a',encoding='utf8') as f:
      proc=await asyncio.create_subprocess_exec(sys.executable,'-B','-X','utf8','-u',str(P/'render_wall.py'),str(sock.getsockname()[1]),token,creationflags=subprocess.CREATE_NO_WINDOW,stdout=f,stderr=f)
     start=time.perf_counter();self.seen=start;self.status={}
     while not self.restart:
      now=time.perf_counter()
      if not self.idle and proc.returncode is not None:
       if proc.returncode==0:
        self.idle=True;self.status={};self.c.update(mode=0,pattern=0,spout=0)
       else:raise RuntimeError('exit '+str(proc.returncode))
      if not self.idle:
       for j in range(6):
        try:raw,peer=sock.recvfrom(60000)
        except (BlockingIOError,ConnectionResetError):break
        if not raw.startswith(token.encode()):continue
        self.seen=now;addr=peer
        state=json.loads(raw[32:])
        if 'fps' in state:self.status=state;failures=0
        if state.get('window'):self.c.update(mode=0,pattern=0,spout=0)
        if 'pick' in state:self.change('pick',state['pick'],m.beat,m.s['bpm'])
       if now-self.seen>(16 if not addr else 5):raise TimeoutError('no renderer heartbeat')
       if addr:
        try:sock.sendto(json.dumps(self.packet(m,now),separators=(',',':')).encode(),addr)
        except OSError:pass
      if self.dirty and now-self.dirty>.65:
       self.dirty=0
       try:await asyncio.to_thread(save,json.loads(json.dumps(self.c)))
       except OSError as e:log('save',e)
      await asyncio.sleep(.018 if addr and not self.idle else .09)
   except Exception as e:
    failures+=1;log('watchdog',traceback.format_exc());self.status={}
    self.c.update(mode=0,pattern=0,spout=0,black=1);self.idle=False
   finally:
    if proc and proc.returncode is None:
     try:proc.kill();await proc.wait()
     except OSError:pass
   if failures>=3 and not self.restart:
    self.idle=True
    while not self.restart:await asyncio.sleep(.2)
    failures=0
   if not self.restart:await asyncio.sleep(min(15,1+failures))
   self.idle=False

