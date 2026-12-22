import laser,wall
from engine import *
from autoloops import Loops,smooth,BOOK,PALETTES
from motion import Travel,center,ORDERS
from copy import deepcopy
import asyncio
import sys
sys.path.insert(0,str(P.parent/"QLC DJ"))
from theme import key
masks += [range(0,8,2),range(1,8,2)]
rates=[.25,.5,1,2,4,8]
custom=P/'my-colors.json'
# Same static colour wheels and peak normalization as SchoolRig::render.
_outer = ('ffffff','ff0000','0000ff','00ff00','a000ff')
_pico = ('ffffff','ff0000','ff6e00','ffff00','00ff00','0000ff','00ffff','a000ff')
_fx = ('ff0000','00ff00','0000ff','ffffff','ffff00','ff00ff','00ffff')
_wheels = [tuple((v,bytes.fromhex(v)) for v in wheel)
           for wheel in (_outer,_pico,_pico,_outer,(),(),(),_fx)]

def rig_color(index, rgb):
 wheel=_wheels[index]
 if not wheel:return rgb
 value=bytes.fromhex(rgb)
 peak=max(1,max(value))
 r,g,b=(x*255//peak for x in value)
 def distance(entry):
  x,y,z=entry[1]
  return (r-x)**2+(g-y)**2+(b-z)**2
 return min(wheel,key=distance)[0]

def lane(i):
 return dict(xy=None,spread=0,zoom=35,edge=50,gobo=0,slew=72,slot=-1,look=-1,a='00dbff' if i<4 else '6843ff',b='ff8974',level=72 if i<4 else 54,
  motion=0,building=False,transition=420,easing=0,beatOrder=0,beatPhase=0,aim=1,beat=0,blend=0,travel=60,depth=60,phase=25,order=0,mirror=0,
  reverse=0,attack=12,release=55,fade=18,mrate=0,brate=0,crate=0)
memory=P/'desk-memory.json'
posKeys=('xy','spread','aim','zoom','edge','gobo','slew')
lastMix=P/'last-mix.json'
def atomic(file,data):
 tmp=file.with_suffix('.tmp')
 tmp.write_text(json.dumps(data))
 tmp.replace(file)
def bounded(v,lo,hi):
 return type(v) in (float,int) and lo<=v<=hi
def valid_color(v):
 return isinstance(v,str) and len(v)==6 and all(c in '0123456789abcdefABCDEF' for c in v)
def pair(v):
 return isinstance(v,list) and len(v)==2
ranges={k:(0,100) for k in 'level travel depth phase attack release fade slew zoom edge beatPhase hit pulseDepth strobeDepth'.split()}
ranges.update(spread=(-35,35),transition=(100,1800),riseMs=(0,200),mirror=(0,1),reverse=(0,1))
limits={'bank':7,'beatOrder':3,'order':3,'motion':12,'aim':10,'beat':9,'blend':4,
        'mrate':6,'brate':6,'crate':6,'gobo':5,'easing':2,'look':11,'slot':7,
        'pair':7,'select':7,'group':10,'zone':5,'recallScene':7,'recallPos':5,
        'storeScene':7,'storePos':5,'save':5}
# A delayed drag may outlive its target when another surface changes selection.
selection_drags=frozenset('xy rgb level phase depth travel zoom edge spread slew fade attack release transition beatPhase'.split())
def checked_lane(i,values):
 if not isinstance(values,dict):raise ValueError('Invalid lane')
 l=lane(i)
 for k,v in values.items():
  if k not in l:continue
  if k=='xy':ok=v is None or pair(v) and bounded(v[0],-65,65) and bounded(v[1],-68,43)
  elif k in ('a','b'):ok=valid_color(v)
  elif k=='building':ok=isinstance(v,bool)
  elif k in ranges:ok=bounded(v,*ranges[k]) or k in ('mirror','reverse') and isinstance(v,bool)
  else:ok=type(v)==int and (-1 if k in ('slot','look') else 0)<=v<=limits[k]
  if not ok:raise ValueError('Invalid fixture '+k)
  l[k]=v
 return l
def snapshot(data,full=False):
 if not isinstance(data,dict) or not isinstance(data.get('lanes'),list) or len(data['lanes'])!=8:raise ValueError('Expected eight fixtures')
 result={'lanes':[checked_lane(i,l) for i,l in enumerate(data['lanes'])]}
 for k,n in [('trim',2),('play',8)]:
  if not isinstance(data.get(k),list) or len(data[k])!=n or not all(bounded(x,0,100) for x in data[k]):raise ValueError(k)
  result[k]=data[k]
 for k,hi in [('rate',5),('mute',255)]+([('mask',255),('hit',100),('riseMs',200),('pulseDepth',100),('strobeDepth',100)] if full else []):
  if type(data.get(k))!=int or not 0<=data[k]<=hi:raise ValueError(k)
  result[k]=data[k]
 if full:
  if not bounded(data.get('bpm'),50,220) or not bounded(data.get('hz'),1,20) or data.get('side') not in ('a','b'):raise ValueError('clock or color side')
  result.update(bpm=data['bpm'],hz=data['hz'],side=data['side'],direct=data.get('direct') is True,darkMove=data.get('darkMove') is True)
 return result
def load_file(path,default,validate):
 if not path.exists():return default
 try:return validate(json.loads(path.read_text(encoding='utf-8-sig')))
 except (ValueError,TypeError,KeyError,OSError) as exc:
  import shutil
  backup=path.with_name(path.name+f'.{time.time_ns()}.invalid')
  try:shutil.copy2(path,backup)
  except OSError as err:print('Settings backup failed:',err,flush=True)
  print(f'Cannot restore {path.name} ({exc}). Check the file before saving.',flush=True)
  return default
wookieFile=P/'wookie-default.json'
wookieDraft=[1,1,0,0,0,None,None]  # No projector coordinates until local verification.
def checked_wookie(v):
 if (type(v)!=list or len(v)!=7 or any(type(n)!=int or not 0<=n<=127 for n in v)
     or not 1<=v[0]<=13 or v[1]==0):
  raise ValueError('Invalid Wookie 9CH cue')
 return v.copy()
def checked_book(data):
 if not isinstance(data,dict):raise ValueError('Invalid memory')
 for k,n in [('pos',6),('scene',8),('names',8),('labels',6)]:
  if k in ('names','labels'):data.setdefault(k,['']*n)
  if not isinstance(data.get(k),list) or len(data[k])!=n:raise ValueError(k)
 if not all(isinstance(v,str) for v in data['names']+data['labels']):raise ValueError('labels')
 for p in data['pos']:
  if p is None:continue
  if not isinstance(p,list) or len(p)!=4:raise ValueError('position')
  for i,v in enumerate(p):
   if set(v)!=set(posKeys):raise ValueError('position keys')
   checked_lane(i,v)
 data['scene']=[snapshot(scene) if scene is not None else None for scene in data['scene']]
 return {k:data[k] for k in ('pos','scene','labels','names')}
def checked_colors(data):
 if not isinstance(data,list) or len(data)!=6 or not all(map(valid_color,data)):raise ValueError('colors')
 return data

def show_media(path):
 """Read the actual QLC+ source tags. An unavailable track must not disable live operation."""
 import xml.etree.ElementTree as ET, wave, struct
 result={}
 audio={f.get('ID'):f.findtext('{*}Source') for f in ET.parse(path).findall('.//{*}Function[@Type="Audio"]')}
 for show,length in ((61,212.427),(161,195.140)):
  try:
   wav=path.parent/audio[str(show-1)]
   with wave.open(str(wav)) as w:
    if abs(w.getnframes()/w.getframerate()-length)>.05:raise ValueError('wrong duration')
    w.setpos(w.getnframes()-1)
    if not w.readframes(1):raise ValueError('truncated WAV')
  except (OSError,ValueError,TypeError,KeyError,EOFError,struct.error,wave.Error) as e:
   result[str(show)]='Check WAV'
   print(f'Show {show} unavailable ({e}). Restore its original WAV and restart.',flush=True)
 return result
def tempo(taps,bpm):
 # Reject bounce, missed beats and a single late or early tap. Fit the
 # surviving intervals to consecutive beat numbers instead of averaging BPM.
 d=[b-a for a,b in zip(taps,taps[1:])]
 if not d:return bpm
 mid=median(d)
 if len(d)==2 and max(d)>1.3*min(d):return bpm
 good=[z for z in d if .8*mid<=z<=1.2*mid]
 if not good:return bpm
 return round(clamp(60*len(good)/sum(good),50,220),1)
class Mixer:
 def __init__(self):
  self.wall=wall.Wall();self.gmEcho=deque(maxlen=80);self.v=defaults.copy();self.v.update({14:0,10:0})
  self.s=dict(audioEnabled=True,audioDevice="",audioState="listening",audioBpm=0,qlcBpm=0,follow=True,page=0,pageSeq=0,displayPage=-1,show=0,pulse=0,division=0,mask=255,bpm=126,rate=2,side='a',look=-1,bank=0,hit=48,
   trim=[82,72],play=[86]*8,slot=-1,lanes=[lane(i) for i in range(8)],
   saved=load_file(custom,['ffe6c5','ff593d','5af6c5','7266ff','ed6cff','91bbff'],checked_colors),
   colors=cfg['colors']+['ff5252','ffcd82','00c5a6','9fb5ff','4122ff','ef66ff','ff637d','ffd636'],midi=False)
  import xml.etree.ElementTree as ET
  outputs=list(ET.parse(P/'Live.qxw').iter('{http://www.qlcplus.org/Workspace}Output'))
  params=outputs[0].find('{*}PluginParameters') if len(outputs)==1 else None
  self.preview=params is not None and outputs[0].get('Plugin')=='ArtNet' and params.get('outputIP')=='127.0.0.1'
  profile=P/'physical.json'
  patch=load_file(profile,{},lambda v:v if isinstance(v,dict) else {})
  axes=('F1','P4','P7','F9')
  def valid_axis(a):
   return isinstance(a,dict) and all(type(a.get(k))==int and bounded(a[k],*r) for k,r in
     [('pan',(0,255)),('tilt',(0,255)),('panSpan',(-64,64)),('tiltSpan',(-64,64))])
  self.s['patchReady']=bool(patch.get('profile')=='school-v1' and type(patch.get('limit'))==int and
        0<patch['limit']<=255 and all(valid_axis(patch.get(k)) for k in axes))
  self.s['preferMicro']=self.s['patchReady'] and patch.get('preferMicro') is True
  self.s['mediaErrors']=show_media(P/'Live.qxw')
  self.s.update(wookieDefault=load_file(wookieFile,wookieDraft.copy(),checked_wookie),wookieSave=0)
  self.derbyWanted=True
  self.s.update(derby=False,derbyIndex=140,fxStrobe=True,fxLead=1,riseMs=110,pulseGlow=0,pulseDepth=60,hz=6.0,strobeDepth=60,strobing=False,locked=False)
  self.gatePhase=0.;self.linkTime=0.;self.smart=None
  laser.init(self.s);self.laserClock=0.;self.laserCut=-1
  self.s.update(activeMotion=[0]*4,activeAim=[0]*4)
  self.gateMask=0;self.heldGate=False;self.sentLevels=[0]*8
  self.book=load_file(memory,None,checked_book) or {'pos':[None]*6,'scene':[None]*8}
  self.book.setdefault('names',['']*8)
  self.book.setdefault('labels',['']*6)
  self.s.update(names=self.book['names'],labels=self.book['labels'],preview=self.preview,outputRoute='Art-Net',frozen=False,solo=0,mute=0,darkMove=False,recall=-1,previous=False)
  self.undo=None;self.soloUntil=0;self.moving=[False]*4
  self.dragSerial=(0,0)
  self.revision=0;self.cache={}
  self.push=asyncio.Event();self.startLevels=[0]*8;self.pressTime=0.
  self.anchor=0.;self.drop=[None]*8
  self.taps=deque(maxlen=7);self.beat=0.;self.last=time.perf_counter()
  # The beat clock advances on input as well as output. Motion needs its own frame time.
  self.frameTime=self.last
  self.directAim=self.directLevel=self.directColor=0
  self.s['direct']=self.preview
  self.aim=[[0,21] for _ in range(4)];self.vel=[[0,0] for _ in range(4)]
  self.travel=[Travel() for _ in range(4)]
  self.epoch=0;self.offsets=[{} for _ in range(8)]
  self.correction=0.;self.changed=0.;self.build=[None]*4
  self.auto=Loops(self.s)
  self.s['lookInks']=[[v[0],v[1],v[3],v[4]] for v in looks]
  self.s['inks']=[PALETTES[k][0] if k in PALETTES else score[2] for k,score in enumerate(BOOK)]
  self.s['motifs']=[[(a|b).bit_count() for a,b in zip(*score[3])] for score in BOOK]
  self.blendFrom=[None]*8
  self.deckSeen=0.;self.transport=0
  self.s['resume']=False
  self.savedMix=load_file(lastMix,None,lambda data:snapshot(data,True))
  if self.savedMix:
   self.s.update(resume=True,bpm=self.savedMix['bpm'])
  self.light=[[0.]*4 for _ in range(8)];self.flash={};self.armed=0
 def saveMix(self):
  if not self.changed:return
  fields=('trim','play','lanes','bpm','rate','side','mask','hit','mute','riseMs','pulseDepth','strobeDepth','hz','darkMove','direct')
  try:atomic(lastMix,{k:self.s[k] for k in fields})
  except OSError as e:print('Mix save failed',e,flush=True)
  self.changed=0.
 def layer(self,i,k):
  l=self.s['lanes'][i]
  rate=rates[l[k+'rate']-1 if l[k+'rate'] else self.s['rate']]
  hz=rate*self.s['bpm']/60
  # Fold only unreachable cycles in musical octaves. The requested setting
  # remains intact, including when BPM is changed again.
  limit={'m':5.65,'b':8.,'c':3.3}[k]
  while hz>limit:hz*=.5;rate*=.5
  pos=self.beat
  if k!='c' and self.drop[i] is not None:pos-=self.drop[i]
  prev,offset=self.offsets[i].get(k,(rate,0))
  if rate!=prev:offset=(offset+pos*(prev-rate))%24
  self.offsets[i][k]=(rate,offset)
  return pos*rate+offset,hz
 def endGate(self):
  self.smart=None
  self.s.update(strobing=False,locked=False)
  self.gateMask=0;self.heldGate=False
  self.push.set()
 def gateDelay(self):
  return (.5-self.gatePhase%.5)/self.s['hz']
 def applyMaster(self):
  raw=round(self.v[15]*self.wall.c['overall']/100)
  self.gmEcho.append((time.perf_counter(),raw))
  self.send(15,raw)
 def reportMaster(self,value,now):
  # QLC+ sends both a widget echo and GM_VALUE. Keep logical rig trim independent.
  if any(now-at<.42 and abs(value-sent)<=1 for at,sent in self.gmEcho):return
  overall=self.wall.c['overall']
  if value>round(255*overall/100):
   if overall:self.v[15]=255
   self.applyMaster()
  elif overall:self.v[15]=round(value*100/overall)
  if not value:laser.cut(self)
 def clearAccents(self):
  # A suppressed Hit must not reappear via the release envelope.
  for _,mask in self.flash.values():self.directLevel|=mask
  self.flash.clear()
  self.s['solo']=0
 def event(self,i,value,now,send):
  if i==15:self.reportMaster(value,now);return
  if (i==10 and not value) or (i==14 and value):
   self.endGate();self.clearAccents();self.s['derby']=False
  if i in (10,14) and value==127:return
  previous=self.v.get(i,0)
  self.v[i]=value
  if (i==10 and not value) or (i==14 and value) or (i==15 and not value):laser.cut(self)
  if i==10:
   self.armed=now if value else 0
   if not value:
    self.auto.clear(255)
    self.s.update(pulse=0,division=0,pulseGlow=0)
  # Use actual Live/Restore edges, never an unsolicited USB reconnect.
  if (i==10 and value and not previous) or (i==14 and previous and not value):
   self.s['derby']=self.derbyWanted and self.derbyReady()
 def derbyReady(self):
  return bool(self.armed and self.v[10] and not self.v[14] and not self.s['show'] and self.s['outputRoute']=='Micro' and self.s.get('usbStatus')=='Streaming')
 def tick(self,t):
  dt=max(0,t-self.last);self.last=t
  if self.s['strobing']:
   self.s['hz']=clamp(self.s['hz'],1.,20.)
   hz=self.s['hz']
   if self.s['outputRoute']=='Micro':hz=40/int(40/hz+.5)
   self.gatePhase=(self.gatePhase+dt*hz)%1
   if t-self.linkTime>1.5 or (self.smart and self.smart[0]=='xl' and t-self.deckSeen>1.5):self.endGate()
  delta=dt*self.s['bpm']/60
  a=self.wall.audio
  # Gently pull the shared grid toward repeated kicks only while following playback.
  if (self.s['follow'] and not self.s['show'] and not self.s['pulse'] and t-self.pressTime>3
      and self.s['audioEnabled'] and self.s['audioState']=='tracking' and abs(self.s['bpm']-self.s['audioBpm'])<1.6
      and a.get('phaseQ',0)>.6 and a.get('confidence',0)>.44 and 0<=t-a['t']<.16):
   err=(a['phase']+(t-a['t'])*self.s['bpm']/60-self.beat-delta+.5)%1-.5
   self.correction=err*.14
  correction=clamp(self.correction*(1-math.exp(-dt/.16)),-delta*.22,delta*.22)
  self.correction-=correction
  self.beat+=delta+correction
  self.laserClock+=(delta+correction)*rates[self.s["rate"]]*rates[self.s["laserSpeed"]]
  self.auto.tick(delta+correction)
  for token in (*self.auto.holds,*self.auto.presses):
   seen=self.deckSeen if token.startswith('xl') else self.linkTime
   if t-seen>1.5:self.auto.release(token)
  self.anchor+=correction
  return min(.05,dt)
 def selected(self):
  return [i for i in range(8) if self.s['mask']>>i&1]
 def act(self,k,x=0,*,source='desk'):
  if not isinstance(k,str):return
  # Reject bad targets before cancelling any active layers or writing state.
  if k in limits and (type(x)!=int or not 0<=x<=limits[k]):return
  if k in ranges and not bounded(x,*ranges[k]):return
  if k=='nudgeBpm':
   if type(x)==int and abs(x)==1:self.act('bpm',self.s['bpm']+x)
   return
  if k=='side' and x not in ('a','b'):return
  if k=='color' and not valid_color(x):return
  if k in ('xy','nudge') and not (pair(x) and all(bounded(a,-180,180) for a in x)):return
  if k in ('strip','play','trim','flash','rgb'):
   if not pair(x) or type(x[0])!=int or not 0<=x[0]<{'trim':2,'flash':10,'rgb':3}.get(k,8):return
   if type(x[1])!=int or not 0<=x[1]<={'flash':1,'rgb':255}.get(k,100):return
  if k in ('bpm','rate','strobeRate','shorten','gm','tap','pulseTap','derbyIndex') and not bounded(x,-1e13,1e13):return
  if k=='shorten' and (type(x)!=int or abs(x)!=1):return
  if k=='loop' and (not pair(x) or type(x[0])!=int or x[0] not in range(len(BOOK)) or not isinstance(x[1],str)):return
  if k=='outputRoute' and x not in ('','Art-Net','Micro'):return
  if k=='undo' and not self.undo or k=='recallScene' and not self.book['scene'][x]:return
  if k=='resumeRig' and (not self.savedMix or self.s['show'] or self.armed):return
  if k=='show':
   if type(x)!=int or x not in (0,61,161):return
   if x:
    self.s['mediaErrors']=show_media(P/'Live.qxw')
    if str(x) in self.s['mediaErrors']:return
  if k=='restoreRig':
   restored=snapshot(x,True)
   if type(x.get('bank'))!=int or not 0<=x['bank']<=7: return
   x=dict(restored,bank=x['bank'])

  if k=='usbStatus':
   self.s['usbStatus']=str(x)[:40]
   if self.s['outputRoute']=='Micro' and x!='Streaming':self.s['derby']=False;self.endGate()
   return
  if k=='smartGate' and (not isinstance(x,list) or len(x)!=2 or x[0]!=('mcu' if source=='mcu' else 'ui')):return
  if k=='wall':
   if not pair(x):return
   self.wall.change(*x,self.beat,self.s['bpm'])
   if x[0]=='overall':self.applyMaster()
   return
  if k=='deckReset':
   # A quick plugin reconnect can beat the heartbeat timeout and lose a key-up.
   for token in (*self.auto.holds,*self.auto.presses):
    if token.startswith('xl'):self.auto.release(token)
   return
  if k=='page':
   if type(x)==int and 0<=x<10:
    self.s['page']=x
    self.s['pageSeq']+=1
   return
  t=time.perf_counter();self.tick(t);s=self.s;v=self.v;ls=s['lanes']
  if (k=='flash' and x[1] or k=='solo' and x) and (not self.armed or not v[10] or v[14] or s['show']):return
  if k in ('drop','pulseTap','shorten','loop','black','gate','sync','flash','beat','motion','look','show','stop','freeze'):
   self.wall.stamp(k,x)
   if k=='black' and not v[14]:self.wall.cut=t+.12
  if k in ('fxStrobe','fxLead'):
   if k=='fxStrobe' and type(x)==bool:s[k]=x
   elif k=='fxLead' and type(x)==int and 0<=x<=2:s[k]=x
   self.push.set()
   return
  if k=='derbyIndex':
   self.s['derbyIndex']=clamp(int(x),6,255);return
  if k=='derby':
   if self.derbyReady():self.derbyWanted=bool(x)
   self.s['derby']=bool(x and self.derbyReady());return
  if k in ('stop','black','reset','outputRoute','show'):self.s['derby']=False
  if k=='outputRoute':
   self.endGate()
   s['outputRoute']=x
   if x!='Art-Net':laser.cut(self)
   return
  if k.startswith('laser'):
   if s['outputRoute']=='Art-Net':laser.control(self,k,x)
   return
  if k in ('stop','black','live','reset','clear','show','restoreRig','resumeRig') or (k=='gm' and x==0):laser.cut(self)
  if k=='reset':laser.init(s)
  if k=='smartGate':
   source,op=x
   if op==1:
    if s['strobing']:self.endGate()
    else:
     self.act('gate',1)
     if s['strobing']:self.smart=(source,t)
   elif self.smart and self.smart[0]==source:
    _,beg=self.smart;self.smart=None
    if op==0 and t-beg<.35 and s['strobing']:self.act('gate',2)
    else:self.endGate()
   return
  if k=='audioEnabled':
   s.update(audioEnabled=bool(x),audioState='listening' if x else 'off',audioBpm=0)
   return
  if k=='tempoHold':
   if x==1:self.act('endPulse')
   self.act('follow',1);return
  if k in ('qlcBpm','follow'):
   if k=='qlcBpm':
    if type(x) not in (int,float) or not 50<=x<=220:return
    s['qlcBpm']=x
   elif s['qlcBpm']:s['follow']=bool(x)
   if s['follow'] and s['qlcBpm']:
    s['bpm']=s['qlcBpm'];self.taps.clear();self.correction=0.
   return
  if k=='reset':s['loopPaint']=[0]*8
  if k.startswith('loop'):
   if k=='loop' and (not self.armed or not v[10]):return
   self.auto.command(k,x,self.beat,t);self.push.set();return
  if k in ('stop','reset','restoreRig','resumeRig','live','recallScene','undo'):
   self.auto.clear(255)
   s.update(loops=[-1]*8,queued=[-1]*8)
  if k in ('clear','look','slot','drop'):self.auto.clear((s['pulse'] if k=='drop' else 0) or s['mask'])
  if k=='sync':
   self.laserClock=self.auto.clock=0.
   self.auto.origins.clear()
   self.auto.pending=[None]*8
   self.auto.holds.clear();self.auto.presses.clear()
  if k=='resumeRig':
   self.endGate();self.act('endPulse');self.drop=[None]*8
   s.update(deepcopy(self.savedMix));s['hz']=clamp(s['hz'],1.,20.);s['follow']=False;s.update(solo=0,frozen=False,recall=-1)
   self.epoch+=1;self.offsets=[{} for _ in range(8)]
   self.changed=t;self.taps.clear();self.correction=0.
   return
  if k in ('flash','gate','pulseTap','shorten','drop','solo') and s['show']:return
  if k=='bank' and getattr(self,'touched',None):return
  if k not in ('resumeRig','flash','solo','gate','show','black','live','stop','gm','strobeOff','bank','sync','storePos','storeScene','endPulse'):
   self.changed=t
  if k=='show':
   if x and x==s['show']:return
   self.act('stop');s['show']=x;self.push.set();return
  if k=='stop':
   if s['show'] and self.wall.fresh(t):
    # Re-enter live coordinates at the last measured pose. Never resume pre-show velocity.
    self.aim=[[clamp(p,-65,65),clamp(q,-68,43)] for p,q in self.wall.pan]
    self.vel=[[0.,0.] for _ in range(4)]
    self.travel=[Travel() for _ in range(4)]
   self.transport+=1
   self.wall.begin=self.wall.ext=0.
   s['show']=0;self.moving=[False]*4
  if k=='live' and s['show']:self.act('stop')
  if k in ('stop','black','live','reset','clear','drop','look','slot'):self.endGate()
  if k not in ('group','select','recallScene','bank','side','gm','solo','live','black','flash','storeScene','storePos'):s['recall']=-1
  if k in ('stop','reset','live','black'):
   self.clearAccents()
   if k in ('stop','reset'):s['frozen']=False
   if k=='reset':s.update(mute=0,darkMove=False)
  # Manual faders bypass the cue envelope for the addressed channels only.
  if k=='level':self.directLevel|=s['mask']
  elif k=='strip':self.directLevel|=1<<x[0]
  elif k=='trim':self.directLevel|=(15,240)[x[0]]
  elif k=='play':self.directLevel|=sum(1<<j for j,l in enumerate(ls) if l['slot']==x[0])
  elif k=='rgb':self.directColor|=s['mask']
  if k=='direct':s['direct']=self.preview and not s['direct']
  elif k=='solo':
   s['solo']=s['mask'] if x else 0;self.soloUntil=t+8
  elif k=='mute':
   if s['mask']&s['mute']==s['mask']:s['mute']&=~s['mask']
   else:s['mute']|=s['mask']
  elif k=='unmute':s['mute']=0
  elif k=='freeze':
   self.moving=[False]*4;s['frozen']=not s['frozen']
  elif k=='darkMove':
   s['darkMove']=not s['darkMove']
   if not s['darkMove']:self.moving=[False]*4
  elif k in ('storePos','storeScene'):
   if k=='storePos':
    self.book['pos'][x]=[{f:deepcopy(l[f]) for f in posKeys} for l in ls[:4]]
   else:self.book['scene'][x]=deepcopy({f:s[f] for f in ('lanes','trim','play','rate','mute')})
   self.book['labels' if k=='storePos' else 'names'][x]=('P ' if k=='storePos' else 'Cue ')+str(x+1).zfill(2)
   atomic(memory,self.book)
  elif k in ('recallScene','undo'):
   scene=self.undo if k=='undo' else self.book['scene'][x]
   if not scene:return
   self.undo=deepcopy({f:s[f] for f in ('lanes','trim','play','rate','mute')})
   self.endGate();self.flash.clear();self.drop=[None]*8
   self.moving=[s['darkMove']]*4
   s.update(deepcopy(scene));s.update(previous=True,recall=x if k!='undo' else -1,solo=0,pulse=0,division=0,frozen=False)
  elif k in ('zone','xy','nudge','spread','zoom','edge','gobo','slew','recallPos'):
   for i in self.selected():
    if i>=4:continue
    l=ls[i];a,b=self.auto.centers[i] or center(l,i)
    pin=s['loopAim'][i]
    a,b=pin.get('pan',a),pin.get('tilt',b)
    if k=='zone':
     # Target parallel audience bands at roughly 5, 10 and 18 m from the truss.
     l.update(xy=[0,[-32,-18,-10,0,20,37][x]],spread=[21,16,10,14,15,12][x])
    elif k=='xy':l['xy']=[clamp(x[0],-60,60),clamp(x[1],-68,42)]
    elif k=='nudge':l['xy']=[clamp(a+x[0],-60,60),clamp(b+x[1],-68,42)]
    elif k=='recallPos':
     if not self.book['pos'][x]:continue
     l.update(deepcopy(self.book['pos'][x][i]))
    else:l[k]=x
    if k in ('xy','zone','nudge','spread','recallPos'):
     if self.auto.centers[i] or self.auto.pending[i]:
      pan,tilt=center(l,i)
      if k in ('zone','xy','recallPos') or (k=='nudge' and x[1]):pin['heightSet']=True
      if k=='zone':pin['tilt']=tilt
      elif k=='nudge':
       if x[0]:pin['pan']=pan
       if x[1]:pin['tilt']=tilt
      elif k=='spread':pin['spread']=l['spread']
      else:pin.update(pan=pan,tilt=tilt,spread=l['spread'] if k=='recallPos' else pin.get('spread',0))
     l['building']=False
     s['frozen']=False
     if s['darkMove']:self.moving[i]=True
     elif k in ('xy','spread','nudge') and self.preview and s['direct']:
      self.directAim|=1<<i
    l['look']=-1
  elif k=='strobeOff':self.endGate()
  elif k=='strobeRate':
   s['hz']=round(clamp(float(x),1.,20.),1)
   if s['strobing']:self.push.set()
  elif k=='riseMs':s[k]=clamp(int(x),0,200)
  elif k=='pulseDepth':s[k]=clamp(int(x),0,100)
  elif k=='strobeDepth':
   s[k]=clamp(int(x),0,100)
   if s['strobing']:self.push.set()
  elif k=='gate':
   if x==0:
    if self.heldGate:self.endGate()
   elif x==2 and s['locked']:self.endGate()
   elif x in (1,2) and self.preview and not v[14] and t-self.linkTime<1.5 and (
      (s['mask'] and self.armed and v[10]) or (self.wall.c['enabled'] and self.wall.c['echo'] and not self.wall.c['black'] and t-self.wall.seen<1)):
    if not s['strobing']:
     self.gatePhase=0.;self.gateMask=s['mask'] if self.armed and v[10] else 0
    if not s['locked']:
     self.heldGate=x==1;s.update(strobing=True,locked=x==2)
    self.push.set()
  elif k=='live':self.send(10,255)
  elif k=='stop':self.send(13,255);self.armed=0;s.update(pulse=0,division=0,pulseGlow=0);self.drop=[None]*8;self.flash.clear()
  elif k=='black':self.send(14,0 if v[14] else 255)
  elif k=='gm':v[15]=round(clamp(x,0,100)*2.55);self.applyMaster()
  elif k=='restoreRig':
   s['direct']=self.preview and x.get('direct',True)
   s['frozen']=x.get('frozen',False)
   if not self.armed and 'positions' in x:self.aim=deepcopy(x['positions'])
   for field in ('pulse','pulseDepth','division','strobeDepth','hz','mute','darkMove'):
    if field in x:s[field]=clamp(x[field],1.,20.) if field=='hz' else x[field]
   for field in ('lanes','bpm','rate','trim','bank','mask','side','hit','play'):
    s[field]=[dict(lane(i),**l) for i,l in enumerate(x[field])] if field=='lanes' else x[field]
  elif k=='endPulse':
   s.update(pulse=0,division=0,pulseGlow=0)
  elif k=='shorten':
   if not s['pulse']:return
   self.push.set()
   s['division']=clamp(s['division']+x,-2,3)
  elif k=='drop':
   target=s['pulse'] or s['mask']
   if not target:return
   prev=s['mask'];s['mask']=target
   self.push.set();self.act('endPulse');self.act('look',4)
   for i in self.selected():
    # Land together on the downbeat, even when the global clock is accelerated.
    self.drop[i]=self.beat;self.offsets[i].clear()
    ls[i].update(mrate=3,brate=3,aim=1,beat=2 if i>=4 else 0,
                 motion=7 if i<4 else 0,level=96 if i<4 else 86,fade=8,attack=5)
   if self.armed and v[10] and not v[14]:self.flash['drop',10]=(t+.24,target)
   s['mask']=prev
  elif k in ('tap','pulseTap'):
   if k=='pulseTap':
    if not s['mask']:return
    if not s['pulse']:s['division']=0
    s['pulse']=s['mask']
   # Align the hit on every press. Filter only the tempo estimator, never the light.
   self.push.set()
   if s['pulse']:self.startLevels=self.sentLevels.copy()
   pressed=t-clamp(time.time()-x/1000,0,.1) if x else t
   if self.taps and pressed-self.taps[-1]>1.45:self.taps.clear()
   if not self.taps or pressed-self.taps[-1]>=.24:self.taps.append(pressed)
   if len(self.taps)>1:
    s['follow']=False;s['bpm']=tempo(list(self.taps),s['bpm'])
   self.pressTime=pressed
   self.anchor=self.beat-(t-pressed)*s['bpm']/60
   # Only slew the master phase. The pulse always responds on the input edge.
   self.correction=round(self.anchor)-self.anchor
  elif k=='sync':
   self.push.set();self.pressTime=t;self.taps.clear()
   self.build=[None]*4;self.beat=self.anchor=self.correction=0.;self.drop=[None]*8
   self.epoch+=1;self.offsets=[{} for _ in range(8)]
  elif k=='bpm':s['follow']=False;s[k]=round(clamp(x,50,220),1);self.taps.clear();self.correction=0.
  elif k=='rate':s[k]=clamp(int(x),0,5)
  elif k=='select':s['mask']^=1<<x
  elif k=='group':s['mask']=255^s['mask'] if x==10 else sum(1<<j for j in masks[x])
  elif k in ('hit','side','bank'):s[k]=x
  elif k in ('trim','play'):s[k][x[0]]=x[1]
  elif k=='strip':ls[x[0]]['level']=x[1]
  elif k=='save':
   if self.selected():
    s['saved'][x]=ls[self.selected()[0]][s['side']]
    atomic(custom,s['saved'])
  elif k=='flash':
   j,on=x
   if on:self.flash[source,j]=(t+(.32 if j==9 else 4),s['mask'] if j>=8 else 1<<j)
   else:self.flash.pop((source,j),None)
  elif k=='reset':
   self.act('stop')
   s.update(lanes=[lane(i) for i in range(8)],mask=255,look=-1,slot=-1,rate=2,trim=[82,72],side='a',play=[86]*8,previous=False)
   self.undo=None;self.offsets=[{} for _ in range(8)]
  else:
   if not self.selected() or k not in ('slot','look','aim','clear','color','rgb','pair','blend','level','motion','mrate','brate','crate','beat','beatOrder','beatPhase','travel','phase','mirror','reverse','depth','order','transition','easing','attack','release','fade'):return
   if k in ('slot','look'):s['frozen']=False
   if k=='slot':s['slot']=x;k='look';x=slots[x]
   else:s['slot']=-1
   s['look']=x if k=='look' else -1
   for i in self.selected():
    l=ls[i]
    if k in ('color','rgb','pair','blend'):
     # Palette changes leave the running phrase and the other groups alone.
     mode=s['loopPaint'][i]
     if k=='pair':mode=1
     elif k=='blend':mode=2+x if x<2 else 1
     elif k=='color' or mode!=1:mode=2+int(s['side']=='b')
     s['loopPaint'][i]=mode
    if i>=4 and k in ('aim','motion','mrate','travel','phase','mirror','reverse','order','transition','easing'):continue
    if k=='look' and i<4:self.moving[i]=s['darkMove']
    if k in ('motion','aim','clear'):l['building']=False
    if k=='aim':
     if i>=4:continue
     if self.auto.centers[i] or self.auto.pending[i]:
      pin=s['loopAim'][i]
      pan,tilt=center(dict(l,xy=None,aim=x),i)
      pin.update(pan=pan,spread=0)
      if x==5 or not pin.get('heightSet'):pin['tilt']=tilt
     l.update(xy=None,spread=0);s['frozen']=False
     if s['darkMove']:self.moving[i]=True
    if k in ('look','clear'):
      self.drop[i]=None;self.offsets[i].clear()
      s['pulse']&=~(1<<i)
      if not s['pulse']:s['division']=0
    if k!='look' and l.get('look')!=-1:l['look']=-1
    if k=='look':
     h,p,a,m,r,hm,pm,mr,sz,d,f=looks[x]
     keep={k:l[k] for k in ('slew','transition','easing','edge','zoom','gobo')}
     l.update(lane(i));l.update(keep)
     l.update(slot=s['slot'],look=x,a=h if i<4 else p,b=p if i<4 else h,
       aim=a,motion=m if i<4 else 0,beat=r if i>=4 else 0,level=hm if i<4 else pm,
       travel=sz,depth=d,fade=f,mrate=mr,attack=12,release=48)
     if x==3 and i<4:l.update(phase=13,order=2,building=True);self.build[i]=None
     if x==6 and i<4:l.update(mirror=1)
     if x==9 and i<4:l.update(phase=25,order=1)
    elif k=='clear':l.update(motion=0,beat=0,blend=0)
    elif k=='color':l[s['side']]=x
    elif k=='rgb':
     c=bytearray.fromhex(l[s['side']]);c[x[0]]=x[1];l[s['side']]=c.hex()
    elif k=='pair':l['a'],l['b']=[cfg['colors'][j] for j in cfg['pairs'][x]]
    elif k in l and (i<4 or k not in ('motion','aim','travel','mrate')):l[k]=x
 def state(self):
  s=self.s
  modes={s['loopPaint'][i] for i in self.selected()}
  s['loopColors']=modes.pop() if len(modes)==1 else -1
  for field in ('look','slot'):
   unique={s['lanes'][i][field] for i in self.selected()}
   s[field]=unique.pop() if len(unique)==1 else -1
  s['stored']={k:[bool(a) for a in v] for k,v in self.book.items()}
  now=time.perf_counter()
  readback=s['show'] and self.wall.fresh(now)
  s['showMs']=max(0,int((now-self.wall.begin)*1000)) if s['show'] and self.wall.begin else 0
  light=self.wall.dm if readback else ([[0]*4]*8 if s['show'] else self.light)
  aim=self.wall.pan if readback else self.aim
  levels=[row[0] for row in light] if s['show'] else self.sentLevels
  if s['show'] and s['outputRoute']=='Micro':levels[7]=0
  count=self.wall.song_clock(s['show'],now)[1] if s['show'] else self.beat
  s['outputRGB']=[bytes(round(clamp(v)) for v in buf[1:]).hex() for buf in light]
  s['rigRGB']=[rig_color(i,c) for i,c in enumerate(s['outputRGB'])] if s['outputRoute']=='Micro' else []
  s['rigMaster']=bool(self.v[15] and self.wall.c['overall'])
  s['whitePulse']=bool(s['fxStrobe'] and s['outputRoute']=='Micro' and s['strobing'] and self.gateMask and s['strobeDepth'] and any(self.gateMask>>i&1 and level for i,level in enumerate(self.wall.base)) and self.gatePhase<.5 and self.v[15] and not self.v[14] and self.wall.c['overall'])
  s['gateMask']=self.gateMask
  s['loopClock']=round(self.auto.clock,3)
  s['loopProgress']={item[0]:round(self.auto.position(item)%(4*BOOK[item[0]][1]),3) for item in self.auto.prev if item}
  s['wallReady']=bool(self.wall.c['enabled'] and self.wall.c['echo'] and self.wall.status and not self.wall.c['black'] and time.perf_counter()-self.wall.seen<1)
  s['wallLinked']=bool(self.wall.c['linkLoops'])
  s['wallLoop']=self.wall.link['index'] if self.wall.link else -1
  s['wallScene']=wall.library[self.wall.link['id']][0] if self.wall.link else ''
  s['wallNext']=wall.library[self.wall.queued][0] if self.wall.queued>=0 else ''
  s['positions']=[[round(a,1),round(b,1)] for a,b in aim]
  s['centers']=[self.auto.centers[i] or center(l,i) for i,l in enumerate(s['lanes'][:4])]
  s['slots']=slots
  s['pulsePhase']=round(((self.beat-self.anchor)*2**s['division'])%1,3) if s['pulse'] else 0
  s['interval']=round(60000/s['bpm']/2**s['division'])
  s['taps']=len(self.taps) if self.taps and self.last-self.taps[-1]<1.45 else 0
  s.update(live=bool(self.v[10] and self.armed),black=bool(self.v[14]),gm=round(self.v[15]/2.55),count=count%4,
    meters=[round(x*self.v[15]*self.wall.c['overall']/65025) if not self.v[14] else 0 for x in levels],held=sorted({j for _,j in self.flash}))
  return s
 def dragActions(self,request):
  seq=(request['stream'],request['seq'])
  if not all(type(v)==int for v in seq) or seq<=self.dragSerial:return []
  self.dragSerial=seq
  actions=request['actions']
  for action in actions:
   if not pair(action):raise ValueError('drag')
   k=action[0]
   if k in selection_drags and request.get('mask',self.s['mask'])!=self.s['mask']:return []
   if k=='rgb' and request.get('side',self.s['side'])!=self.s['side']:return []
  return actions
 async def http(self,r,w):
  try:
   while True:
    hdr=(await asyncio.wait_for(r.readuntil(b'\r\n\r\n'),5)).decode().lower()
    if hdr.startswith('get /'+key.lower()+'/'):
     name=hdr.split()[1].split('?')[0].split('/')[-1]
     if name not in [str(i)+'.jpg' for i in range(len(wall.library))]:break
     try:raw=await asyncio.to_thread((wall.cache/name).read_bytes)
     except OSError:break
     w.write(b'HTTP/1.1 200 OK\r\nContent-Type: image/jpeg\r\nCache-Control: no-store\r\nContent-Length: %d\r\n\r\n'%len(raw)+raw);await w.drain();continue
    if not hdr.startswith('post /'+key.lower()+' http/'):break
    n=int(hdr.split('content-length:')[1].split()[0])
    if not 0<n<16384:break
    request=json.loads(await asyncio.wait_for(r.readexactly(n),3))
    if isinstance(request,dict) and 'wall' in request:
     for op in request['wall']:self.act('wall',op)
     data=json.dumps(self.wall.ui(request.get('compact',False),request.get('known',-1)),separators=(',',':')).encode()
     w.write(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n'%len(data)+data);await w.drain();continue
    partial=isinstance(request,dict)
    if partial:
     self.linkTime=time.perf_counter()
     if 'displayPage' in request:self.s['displayPage']=request['displayPage']
    if not partial:self.deckSeen=time.perf_counter()
    actions=request['actions'] if partial else request
    stream=partial and 'stream' in request
    if stream:actions=self.dragActions(request)
    for a in actions:
     if not isinstance(a,list) or len(a) not in (1,2):raise ValueError('action')
     if a[0]=='saveWookieDefault':
      # Only accept a normal desk edit. This never updates DMX or arms a cue.
      if partial and not stream and len(a)==2 and self.s['outputRoute']=='Micro':
       seq=abs(self.s['wookieSave'])+1
       try:
        cue=checked_wookie(a[1])
        atomic(wookieFile,cue)
       except (OSError,ValueError):
        self.s['wookieSave']=-seq
       else:
        self.s.update(wookieDefault=cue,wookieSave=seq)
      continue
     self.act(*a)
    if actions:self.push.set()
    if stream:
     w.write(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
     await w.drain()
     continue
    state=self.state()
    if partial:
     if request.get('light') and request['rev']==self.revision:
      state={k:state[k] for k in ('page','pageSeq','count','positions','meters','pulseGlow','pulsePhase','gm','black','live','strobing','locked','gateMask','hz','strobeDepth','whitePulse','fxStrobe','fxLead','rigMaster','laserOn','laserPattern','laserMode','laserSource','laserCue','laserRays')}
     # A single local console receives only changed bindings. A lost reply forces a full refresh.
     sync=request['rev']==self.revision and self.revision!=0
     changed={k:v for k,v in state.items() if not sync or self.cache.get(k)!=v}
     self.cache.update(deepcopy(changed))
     self.revision+=1
     state={'rev':self.revision,'fields':changed}
    body=json.dumps(state,separators=(',',':')).encode()
    w.write(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n'%len(body)+body);await w.drain()
  except (TimeoutError,ConnectionError,asyncio.IncompleteReadError):pass
  except (ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError,OSError) as exc:
   print('Live request rejected:',exc,flush=True)
   w.write(b'HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
  finally:w.close()
 def frame(self,now):
  dt=clamp(now-self.frameTime,0,.05);self.frameTime=now
  self.tick(now);s=self.s;out={};live=self.armed and self.v[10]
  if self.flash:self.flash={k:v for k,v in self.flash.items() if v[0]>now}
  if now>=self.soloUntil:s['solo']=0
  if self.linkTime and now-self.linkTime>1.5 and (self.flash or s['solo']):self.clearAccents()
  for i,base in enumerate([161,225,257,193,121,101,111,131]):
   l=s['lanes'][i];n=i%4
   previous=self.auto.prev[i]
   item=self.auto.resolve(i,self.beat,now)
   if previous!=item:self.blendFrom[i]=self.light[i].copy()
   if item:l,autoBeat,autoHz=self.auto.apply(i,l,item,now)
   elif self.auto.fade[i]:l=dict(l,transition=max(100,s['loopRelease']))
   j=ORDERS[l['beatOrder']][n]
   if i<4:
    s['activeMotion'][i]=l['motion'];s['activeAim'][i]=l['aim']
    beat,hz=self.layer(i,'m')
    if item:beat,hz=autoBeat,autoHz
    if live and l['motion']==11 and l['building']:
     if self.build[i] is None:self.build[i]=beat
     beat-=self.build[i]
    else:self.build[i]=None
    self.moving[i]=self.travel[i].step(l,i,beat,hz,self.aim[i],self.vel[i],now,dt,self.preview,s['frozen'] or not live,s['darkMove'],bool(self.directAim>>i&1),(self.epoch,item[2] if item else 0,s['loopPhase'] if item else 0))
    pan=round(65536*(1/3+self.aim[i][0]/540))
    tilt=round(65536*(.5-(90+self.aim[i][1])/270))
   motionPhase=beat if i<4 else self.beat
   b,r=self.layer(i,'b')
   b-=j*l['beatPhase']/100
   u=b%1;step=math.floor(b);ch=l['beat']
   # The two rows answer one another on skip and roll. Other patterns
   # remain aligned in physical left-to-right order.
   if ch==9:step=math.floor(b*2);u=b*2%1
   w=[1,(j>=2)==bool(step%2),(j in (0,3))==bool(step%2),j==step%4,j==3-step%4,
      j==(0,2,1,3,2,0,3,1)[(step+4*(i//4))%8],1,j==(0,1,2,3,2,1)[step%6],
      j%2==step%2,j==(step+2*(i//4))%4][ch]
   env=.5+.5*math.cos(math.pi*clamp((u-.07)/(.28+.006*l['release']),0,1)) if ch==6 else 1
   density=r*(2 if ch==9 else 1)
   if ch and ch!=6:
    # Let the old column recede before the next arrives. Keep the paired
    # exchanges broad, and give the skipping and rolling notes a short pick.
    taper=(0,.26,.30,.56,.56,.78,0,.49,.35,.82)[ch]
    env=1-taper*smooth((u-.22)/.78)
   level=l['level']*s['trim'][int(i>=4)]*.0255*(1-.83*l['depth']/100*(1-w*env)*min(1,3/density))
   if l['slot']>=0:level*=s['play'][l['slot']]/100
   rolling=bool(s['pulse']>>i&1)
   if rolling:
    # Preserve the beat at low rates. Distribute dense rolls across the rig.
    div=s['division'];speed=2**div*s['bpm']/60
    beat=(self.beat-self.anchor)*2**div
    count=s['pulse'].bit_count()
    # Keep subdivisions on the master grid. The next crest opens before its beat.
    lanes=min(2**max(0,div),1<<(count.bit_length()-1))
    rank=(s['pulse']&((1<<i)-1)).bit_count()
    phase=((beat-rank)%lanes)/lanes
    period=lanes/speed
    rise=min(s['riseMs']*.001,period*.32)
    age=phase*period
    ease=smooth
    if rise and age>period-rise:crest=ease((age-period+rise)/rise)
    else:crest=1-ease((age-.055*period)/(.51*period))
    # Avoid high-contrast rapid repeats on undersized groups.
    if speed/lanes>3.7:crest=1-(1-crest)*min(1,(3.7*lanes/speed)**2)
    peak=l['level']*s['trim'][int(i>=4)]*.0255
    if l['slot']>=0:peak*=s['play'][l['slot']]/100
    rollDim=peak*(1-s['pulseDepth']/100*(1-crest))
    # Re-taps start where each dimmer actually was, including during staggered rolls.
    since=now-self.pressTime
    if self.pressTime and since<min(.035,period*.15) and rank%lanes==0:
     attack=ease((since+.012)/min(.035,period*.15)) if rise else 1
     rollDim=self.startLevels[i]+(peak-self.startLevels[i])*attack
    if rank==0:s['pulseGlow']=crest
   b,r=self.layer(i,'c')
   mix=[0,1,.5-.5*math.cos(math.pi*(b+n)),.5-.5*math.cos(math.pi*(b-n)/2),.5-.5*math.cos(math.pi*b/4)][l['blend']]
   col=[math.sqrt(a*a*(1-mix)+z*z*mix) for a,z in zip(bytes.fromhex(l['a']),bytes.fromhex(l['b']))]
   if self.auto.fade[i]:
    start,duration=self.auto.fade[i]
    alpha=smooth((now-start)/duration) if duration else 1
    if alpha>=1:self.auto.fade[i]=None
    else:
     origin=self.blendFrom[i]
     level=origin[0]+(level-origin[0])*alpha
     col=[a+(b-a)*alpha for a,b in zip(origin[1:],col)]
   self.wall.lanes[i]=[ch,step+u,density,int(l['reverse']),int(l['building']),l['blend'],l['motion'],round(motionPhase,4),int(w),round(b,4)]
   hit=any(m>>i&1 for _,m in self.flash.values())
   if hit:level+=(240-level)*s['hit']/100
   buf=self.light[i]
   for k,dest in enumerate((level,*col)):
    tau=(.024 if hit else (.018+.0018*l['attack'] if dest>buf[k] else .04+.0022*l['release'])) if not k else max(.001,l['fade']*.004,.075 if l['blend']>=2 else 0)
    if not k and ch and not hit:
     # A sixteenth-note run must release faster than a slow vocal pulse.
     if dest>buf[k]:tau=min(.016+.00125*l['attack'],.15/density)
     else:tau=min(tau,(.16+.003*l['release'])/density)
    if (self.directColor if k else self.directLevel)>>i&1:buf[k]=dest
    else:buf[k]+=(dest-buf[k])*(1-math.exp(-dt/tau))
   if not live:buf[0]=0
   dim,r,g,blue=[round(clamp(x)) for x in buf]
   if rolling and live and not hit:
    dim=round(clamp(rollDim))
   if (s['solo'] and not (s['solo']>>i&1)) or (s['mute']>>i&1) or (i<4 and self.moving[i]):dim=0
   if i<4:dim=round(dim*self.travel[i].fade)
   # Restrict repeated large onsets from accent, pulse and loop.
   guard=self.wall
   if not live or self.v[14]:dim=0
   elif dim>guard.previous[i]+54:
    if now-guard.lastRise[i]<.50:dim=min(dim,guard.previous[i]+round(280*dt))
    else:guard.lastRise[i]=now
   guard.previous[i]=dim
   # Limit the underlying look, then apply the manual gate. The dark half
   # must not feed back into the next bright half or the wall's base level.
   guard.base[i]=dim
   fxGate=i==7 and s['outputRoute']=='Micro' and s['strobing'] and self.gateMask and s['strobeDepth']
   if fxGate and not s['fxStrobe']:dim=0
   elif s['strobing'] and (self.gateMask>>i&1 or fxGate) and self.preview and self.gatePhase>=.5:
    dim=round(dim*(100-s['strobeDepth'])/100)
   self.sentLevels[i]=dim
   # Micro applies all selected masters atomically on its own frame clock.
   if s['outputRoute']=='Micro':dim=guard.base[i]
   values=([dim,pan//256,pan%256,tilt//256,tilt%256,round(2.55*l['edge']),round(2.55*l['zoom']),0,255-r,255-blue,255-g,0,[0,16,35,54,73,91][l['gobo']]]+[0]*8+[255,0] if i<4 else [dim,r,g,blue])
   for offset,x in enumerate(values):out[base+offset]=x
  # Strip eight follows the same mix envelope as every other fixture.
  out[135]=out[136]=0
  if s['outputRoute']=='Micro':
   if not s['derby'] or not self.derbyReady():
    out[131]=0
    self.sentLevels[7]=0
   self.wall.base[7]=out[131]
   out[135]=s.get('derbyIndex',64) if s.get('derby') else 0
   out[136]=255 if s.get('derby') else 0
  laser.render(self,now,out)
  self.directAim=self.directLevel=self.directColor=0
  return out

