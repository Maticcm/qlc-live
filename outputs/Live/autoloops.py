"""One score per loop. Each hex digit lights a subset of a row, bit 0 at audience left.
Bar tokens encode formation, path, direction of propagation and phrase variation."""
from math import floor,cos,pi,ceil
from functools import lru_cache
from engine import clamp
from motion import POSES
# name | bars | two inks | spot and floor eighth notes | path per phrase (aim:motion)
scores="""Crossfire|2|ff0022 002bff|5050a00a|0c030306|3:8 1:8
Ricochet|1|ff7800 00bdff|18042081|04201802|0:6
Domino|2|00ff83 5900ff|10204080|01020408|6:10 7:10
Tornado|4|00b8ff 7900ff|12481248|84218421|2:3 1:3 8:12 2:3
Overdrive|8|ff1400 ffa000|9030690c|0a050a03|2:10 3:2 0:8 1:7
Collision|2|00bfff ff006a|9060060f|06090960|1:1 4:0
Ping Pong|2|ff7400 00fca8|3000c00c|00120840|6:10 7:10
Polyrhythm|4|5920ff ff3900|90060090|12481248|0:5 1:5
Reactor|8|00ff76 008aff|60069009|18248142|5:9 2:5 4:11 1:2
Drop Attack|4|00cfff 4a00ff|f0009090|06900609|1:7 1:2 3:8 4:0
Duality|4|ff8c00 143aff|98009100|24284281|0:10 3:4
Final Boss|16|ff003b 00b8ff|9006500a|08421248|2:0 3:8 6:10 7:10 1:3 2:11 4:0 1:7
Sidechain|1|bf00ff 1c00ff|99996666|00660099|1:9
Gallows|2|ff001c 9000e0|90000006|01248042|5:0 3:2
Velvet Rope|4|ff5500 d300ff|3110c880|02400810|2:12 0:12
Stairwell|2|00e4a4 ff7200|137fc840|84001248|8:11 0:5
Backspin|4|5200ff ff0080|84211248|303cc303|1:3 2:3 4:3 0:6
Heatwave|4|ff2500 ffa700|1638c961|90846012|0:5 1:6 0:5 3:5
Cut Glass|1|00daff 001aff|5a05a050|60900609|3:2
Aftershock|2|ff4500 7000ff|f0006000|09842100|4:9 1:1
Slipstream|4|00ffbf 0050ff|11224488|00804021|6:10 0:10 7:10 1:12
Switchback|4|ff0058 ff9200|12488421|9006300c|3:4 0:4 1:4 2:2
Cathedral|8|ffb000 2800ff|90066009|00300c00|5:0 2:7 4:0 1:9
Last Train|16|ff3500 00acff|5060a090|01802442|0:6 8:11 6:10 7:10 3:8 2:5 4:2 1:7"""
BOOK=[]
for line in scores.splitlines():
 name,bars,inks,h,p,path=line.split('|')
 BOOK.append((name,int(bars),inks.split(),[tuple(int(c,16) for c in r) for r in (h,p)],[tuple(map(int,v.split(':'))) for v in path.split()]))
# Palette cues at scored phrase boundaries. Custom A/B and solid overrides win.
PALETTES={
 4:[('ff0028','7e00ff'),('ff0050','ff4300'),('ff2400','ff8500'),('ff5000','ffc000')],
 8:[('004cff','5200ff'),('006aff','00caff'),('00b5ff','00ff9a'),('00ff60','bbff00')],
 11:[('7500ff','1700ff'),('ff0068','5800ff'),('ff0030','ff7000'),('ff7000','ff0040'),
     ('00dcff','0040ff'),('00ffad','00afff'),('7400ff','3000ff'),('ff0020','004cff')],
 22:[('2013ff','8700ff'),('9b00ff','ff0077'),('ff0048','ff6800'),('ffb000','4800ff')],
 23:[('ff1e00','ff7800'),('ff5100','ff0072'),('ff0070','7b00ff'),('7800ff','001fff'),
     ('002fff','00bdff'),('00edff','00ff91'),('009dff','3600ff'),('ff2600','00acff')]
}
def smooth(x):return .5-.5*cos(pi*clamp(x,0,1))
def phrase(k,b,i):
 _,bars,inks,rows,path=BOOK[k]
 bar=int(b//4)%bars
 part=bar*len(path)//bars
 aim,motion=path[part]
 outer=i%4 in (0,3)
 floorRow=i>=4
 speed=(.5 if k in (3,10,14,16,21,22) else 1)
 offset=(0,12,8,25,0,0,0,25,14,0,16,20,0,0,12,16,25,25,0,0,8,0,0,18)[k]
 rev=(k in (2,6,14,17,20,21) and bar%2 or k==16 and bar<2)
 scale=1
 if k in (4,8,11,23):
  scale=.42+.58*(bar+1)/bars
  if k==11 and part==6:scale=.18
 # Leave travel for the cross-stage handoff in Domino. A full-size
 # overrun here would demand a second reversal immediately before the hit.
 if k==2:scale=.56
 if k==10 and not outer:motion=5;speed=1
 if k==13 and outer:motion=0
 if k==14 and not outer:motion=3
 if k==17 and not outer:rev=not rev
 if k==20:speed=.5
 if k==22 and not outer:motion=9
 return aim,motion,speed,offset,bool(rev),scale,bar,part

@lru_cache(maxsize=2048)
def grid(k,i,reverse,bar):
 _,bars,inks,rows,path=BOOK[k]
 part=bar*len(path)//bars
 r=i//4;j=i%4
 t=2.
 if k==7 and not r:t=1.5
 if k==4 and bar>=6:t*=2
 if k==8:t*= (.5,1,1,2)[part]
 if k==11 and part in (1,4,7):t*=2
 if k==23:t*= (.5,1,1,1,2,1,2,2)[part]
 if k==10 and not r:t*=.5
 if k==12 and not r:t=1.
 offset=.26*r if k==14 else .5*j if k==17 else 0
 step=0
 if reverse ^ bool(k in (2,6,15,20,21) and bar%2):j=3-j
 row=rows[r]
 if k==11:
  row=BOOK[(13,0,6,6,3,8,5,9)[part]][3][r]
 if k==23:
  row=BOOK[(1,15,20,20,0,17,18,9)[part]][3][r]
 if k in (3,4,8,16,22):step+=bar*(1 if r else -1)
 if k==7 and r:step+=bar
 if k==5 and bar==1 and not r:row=(15,15,6,0,9,0,0,0)
 if k==9 and bar==3:row=(9,0,6,0,0,0,0,0) if not r else (3,0,12,0,6,0,0,0)
 if k==19 and bar==1:row=(9,0,6,0,0,0,0,0) if not r else (0,1,2,4,8,4,2,1)
 if k==16 and bar in (1,2):j=3-j
 return t,offset+step,row,1<<j,j

def accent(k,b,i,reverse,bar,part):
 bars=BOOK[k][1]
 r=i//4
 speed,shift,row,bit,j=grid(k,i,reverse,bar)
 # Whole-cycle phase even for a six-against-eight row or half-time ramp.
 local=b%(bars*4)
 t=local*speed+shift
 step=floor(t);u=t-step
 tail=.30 if k in (1,2,15,18,21) else .68 if k in (3,14,17,22) else .48
 # Read the actual previous row through direction changes and the wrap.
 # No ghost notes borrowed from an upcoming bar. Decay once per onset.
 peak=0.
 for back in range(4):
  if step-back<4*bar*speed+shift:
   prev=(bar-1)%bars
   rate,offset,pattern,channel,_=grid(k,i,reverse,prev)
   edge=4*(prev+1)*rate+offset
   n=ceil(edge)-1
   while n>=prev*4*rate+offset:
    age=(local-bar*4)*speed+edge-n
    if age>=4:break
    if pattern[n%8]&channel:
     peak=tail**(max(0.,age-.12)**1.25)
     break
    n-=1
   break
  if row[(step-back)%8]&bit:
   age=back+u
   # A short shoulder on the pick, followed by one continuous release.
   peak=tail**(max(0.,age-.12)**1.25)
   break
 base=.29 if not r else .34
 if k in (1,2,13,18):base=.14 if not r else .24
 if k==12:peak=1-smooth((b%1-.1)/.85) if r else smooth(b%1)
 if k==22:base=.54 if not r else .32
 if k in (4,8,23):base+=.23*bar/(bars-1)
 if k==11 and part==6:base*=.4;peak*=.55
 if k==9 and bar==3:
  breath=smooth((b%4-2)/.56)
  base*=1-.78*breath;peak*=1-.75*breath
 color=r
 if k in (0,5,10,13,18,21):color^=int(j in (1,2))
 if k in (1,6,14,20):color^=int(j>=2)
 if k in (3,4,7,8,11,15,16,17,22,23):color^=int(part%2)
 if k in (2,9,19):color^=int(bar%2)
 return base+(1-base)*peak,color

class Loops:
 def __init__(self,s):
  self.s=s
  self.base=[None]*8;self.holds={};self.presses={};self.pending=[None]*8
  self.prev=[None]*8;self.fade=[None]*8
  self.clock=0.;self.serial=0;self.origins={}
  self.centers=[None]*4
  self.wallNotes=[None]*8
  s.update(loopAim=[{} for _ in range(4)])
  s.update(loopNames=[a[0] for a in BOOK],loopBars=[a[1] for a in BOOK],loops=[-1]*8,queued=[-1]*8,
   loopRate=2,loopEnergy=90,loopSize=76,loopPhase=0,loopReverse=0,loopColors=0,loopPaint=[0]*8,loopMode=0,loopQuant=0,loopFade=320,loopRelease=360,loopBank=0)
 def clear(self,mask):
  for i in range(8):
   if mask>>i&1:self.base[i]=self.pending[i]=None
  for token,(_,targets) in list(self.presses.items()):
   for i in list(targets):
    if mask>>i&1:del targets[i]
   if not targets:del self.presses[token]
  for key,(m,item) in list(self.holds.items()):
   if m&~mask:self.holds[key]=(m&~mask,item)
   else:del self.holds[key]
 def release(self,token,now=None):
  self.holds.pop(token,None)
  pressed=self.presses.pop(token,None)
  if not pressed or (now is not None and now-pressed[0]<.60):return
  for i,(base,pending,serial) in pressed[1].items():
   # If a newer temporary cue covers this one, unwind its saved layer too.
   for _,targets in self.presses.values():
    if i not in targets:continue
    a,b,newer=targets[i]
    if newer<=serial:continue
    if b and b[2]==serial:targets[i]=(base,pending,newer)
    elif a and a[2]==serial:targets[i]=(base,b or pending,newer)
   if self.pending[i] and self.pending[i][2]==serial:
    # While the key was down the earlier base may already have changed.
    self.pending[i]=pending
   elif self.base[i] and self.base[i][2]==serial:
    self.base[i],self.pending[i]=base,self.pending[i] or pending
   elif not self.pending[i] and not self.base[i]:
    self.base[i],self.pending[i]=base,pending
 def command(self,k,x,beat,now):
  s=self.s;mask=s['mask']
  if k=='loopAim':
   for i in range(4):
    if mask>>i&1:s['loopAim'][i]={}
   return
  if k=='loopColors':
   if type(x)==int and 0<=x<=3:
    for i in range(8):
     if mask>>i&1:s['loopPaint'][i]=x
   return
  if k=='loopUp':
   self.release(str(x),now)
   return
  if k in ('loopStop','loopOff'):
   self.clear(255 if k=='loopStop' else mask);return
  if k=='loop':
   if not mask or s['show']:return
   n,token=x
   if type(n)!=int or not 0<=n<len(BOOK):return
   q=(0,1,4)[s['loopQuant']]
   start=ceil(beat/q-1e-6)*q if q else beat
   if not any(self.base) and not any(self.pending) and not self.holds:
    self.clock=(beat-start)*2**(s['loopRate']-2)
   self.serial+=1
   item=(n,start,self.serial)
   if s['loopMode']:self.holds[str(token)]=(mask,item)
   else:
    if str(token).startswith(('ui','xl','mcu')):
     self.presses[str(token)]=(now,{i:(self.base[i],self.pending[i],self.serial) for i in range(8) if mask>>i&1})
    off=all((self.pending[i] or self.base[i] or (-1,))[0]==n for i in range(8) if mask>>i&1)
    for i in range(8):
     if mask>>i&1:
      if not off:self.pending[i]=item
      elif self.pending[i]:self.pending[i]=None
      else:self.base[i]=None
   return
  limits={'loopRate':(0,4),'loopSize':(0,100),'loopEnergy':(0,100),'loopPhase':(0,100),'loopFade':(100,1600),'loopRelease':(0,1600),'loopQuant':(0,2),'loopMode':(0,1),'loopReverse':(0,1),'loopBank':(0,1)}
  if k in limits and type(x)==int:s[k]=clamp(x,*limits[k])
 def tick(self,beats):self.clock+=beats*2**(self.s['loopRate']-2)
 def position(self,item):
  return self.clock-self.origins.get(item[2],0.)
 def resolve(self,i,beat,now):
  s=self.s
  item=self.pending[i]
  if item and beat>=item[1]:
   self.base[i]=item;self.pending[i]=None
  a=self.base[i];pending=self.pending[i]
  for mask,h in self.holds.values():
   if mask>>i&1:
    if beat>=h[1]:a=h
    else:pending=h
  # Store the origin at the resolved beat, compensating the first frame's overshoot.
  if a and a[2] not in self.origins:
   self.origins[a[2]]=self.clock-max(0.,beat-a[1])*2**(s['loopRate']-2)
  if i==7 and len(self.origins)>48:
   keep=[*self.base,*self.pending,*[h for _,h in self.holds.values()]]
   for _,targets in self.presses.values():
    for original,queued,_ in targets.values():keep.extend((original,queued))
   self.origins={x[2]:self.origins[x[2]] for x in keep if x and x[2] in self.origins}
  s['queued'][i]=pending[0] if pending else -1
  s['loops'][i]=a[0] if a else -1
  if i<4 and not a and not pending:
   self.centers[i]=None
   s['loopAim'][i]={}
  if a!=self.prev[i]:
   self.fade[i]=(now,(s['loopFade'] if a else s['loopRelease'])/1000)
   self.prev[i]=a
  return a
 def apply(self,i,l,item,now):
  s=self.s;k=item[0]
  b=self.position(item)+4*s['loopPhase']/100
  aim,motion,speed,offset,rev,scale,bar,part=phrase(k,b,i)
  amp,c=accent(k,b,i,bool(s['loopReverse']),bar,part)
  self.wallNotes[i]=(b,amp,bar,part,rev ^ bool(s['loopReverse']),scale)
  mode=s['loopPaint'][i]
  palette=PALETTES[k][part] if k in PALETTES else BOOK[k][2]
  ink=palette[c] if mode==0 else l['ab'[c if mode==1 else mode-2]]
  rate=2**(s['loopRate']-2)
  
  hz=rate*s['bpm']/60
  xy=None;spread=0
  size=s['loopSize']
  if i<4:
   pin=s['loopAim'][i]
   # At double and quadruple time reduce the distance between formations.
   # Absolute operator pins always win. Do not divide or reset the beat.
   room=min(1.,((2.26+.012*l['slew'])/hz)**1.65)
   if speed==.5:size*=room
   def focus(index):
    x,y=POSES[index][i]
    return [pin.get('pan',x*room),pin.get('tilt',15+(y-15)*room)]
   if pin or room<1:
    xy=focus(aim)
    spread=pin.get('spread',0)
   self.centers[i]=xy or POSES[aim][i]
  lane=dict(l,xy=xy,spread=spread,aim=aim,motion=motion,building=False,travel=round(scale*size),
   phase=offset if motion in (5,6,11) else 25+offset,order=0,mirror=k in (5,9,22),reverse=bool(rev)^bool(s['loopReverse']),
   transition=s['loopFade'],beat=0,blend=0,a=ink,level=l['level']*amp*s['loopEnergy']/90,
   attack=3,release=18,fade=l["fade"] if mode else 25)
  if i<4 and not s['darkMove']:
   lane['gesture']=(tuple(sorted(pin.items())),s['loopSize'],s['loopReverse'])
   # Anticipate a scored bar, including the last-to-first join. Evaluate
   # both moving curves at the same clock, so velocity survives the splice.
   remaining=4-b%4
   lead=clamp(hz*(1.12+.004*(100-l['slew'])),1.,3.92)
   if k in (0,2,6):lead=min(3.96,lead*1.29)
   if remaining<lead:
    aim2,m2,rate2,offset2,rev2,scale2,_,_=phrase(k,(floor(b/4)+1)*4,i)
    if (aim,motion,rev,scale)!=(aim2,m2,rev2,scale2):
     xy2=focus(aim2) if xy else None
     future=dict(lane,aim=aim2,xy=xy2,motion=m2,travel=round(scale2*size),
                 phase=offset2 if m2 in (5,6,11) else 25+offset2,reverse=rev2^bool(s['loopReverse']))
     u=1-remaining/lead
     lane['arrival']=(future,b*rate2,hz*rate2,smooth(u*1.14))
  return lane,b*speed,speed*hz
