"""One visual interpretation of the timestamped, resolved lighting frames."""
import math, time
from wall import library,clamp
from collections import deque
def sat(x):return clamp(x,0.,1.)
def category(i):return 0 if i<6 else 1 if i<12 else 2 if i<18 else 3
def smooth(v,d,dt,ms):
 return v+(d-v)*(1-math.exp(-dt*1000/max(1,ms)))
def rgb(code):return tuple(v/255 for v in bytes.fromhex(code))
def blend(a,b,f):return tuple(x+(y-x)*f for x,y in zip(a,b))
class Director:
 def __init__(self):
  self.kick=self.drive=self.bass=self.hi=self.balance=0.
  self.tension=0.;self.reveal=0.;self.impact=0.;self.rest=0.;self.openness=.45;self.lastHero=-100.;self.charge=0.
  self.stage='Establish';self.family=0;self.cool=0;self.word=0;self.gate=(0.,0.,1.);self.bar=0.;self.lastCue=-1
  self.gateColor=(0.,0.,0.);self.gateMask=0;self.gateLead=-1;self.gateLast=None
  self.spin=0.;self.loopMotion=(0.,0.,0.,0.);self.loopName='';self.queue=deque(maxlen=50);self.last=time.perf_counter();self.since=self.last
  self.age=0;self.t=0;self.env={};self.gain=1;self.fx=[];self.level=1;self.energy=0;self.section='quiet';self.armed=-100
  self.seq=-1;self.previous=0;self.current=-1;self.transition=0;self.span=1;self.start=-10;self.next=0
  self.pal=[];self.drop=-10;self.lastBeat=0;self.onset=-100;self.jump=0;self.phase=1;self.pick=None
 def choose(self,d):
  c=d['c']
  # Two coherent families. Warm tracks hold the skyline through the breakdown.
  themes=((25,28,23,29,27,24,30,26),(32,30,26,25,28,24,32,25))
  family=themes[self.family]
  choices=family+tuple(i for i in range(23,33) if i!=31 and i not in family)
  def score(i):
   name,l,h,bpm,sec,style=library[i]
   recent=5.-.59*d['history'].index(i) if i in d['history'] else 0
   penalty=max(0,l-self.level,self.level-h)*2.1
   cat={23:1,24:2,25:3,26:2,27:1,28:1,29:3,30:4,32:4}[i]
   arc={23:(29,28),24:(26,27),25:(24,27),26:(30,24),27:(23,25),28:(23,30),29:(27,23),30:(32,26),32:(30,25)}
   return (1.45*(sec==self.section)-penalty-.018*abs(d['bpm']-bpm)-recent+
    .74*(i in c['fav'])+.87*(i in arc.get(self.current,()))+1.6*(c['style']==cat)+
    1.12*(i in family)+.43*(i==family[(len(d['history'])+1)%8])+.9*(i==28 and d['live'])+
    .5*(i in (24,27) and self.charge>.34)+.29*(i in (26,32) and self.pal[0][0]>self.pal[0][2]))
  return max((i for i in choices if i!=self.current),key=score)
 def frame(self,now):
  top=self.queue[-1];c=top['c'];t=now-c['delay']*.001
  d=next((x for x in reversed(self.queue) if x['t']<=t),self.queue[0])
  self.dt=dt=clamp(now-self.last,.0001,.06);self.last=now
  self.black=bool(not c['enabled'] or c['black'] or top['black'] or now-top['t']>.45 or not c['overall'] or not c['master'] or not c['ceiling'])
  self.frozen=bool(c['freeze'] or top['freeze'])
  if self.frozen and self.current>=0:self.pick=None;return
  self.age+=dt
  self.pick=None
  beat=d['clock']+clamp(t-d['t'],0,.16)*d['bpm']/60
  self.gate=((d['gatePhase']+clamp(t-d.get('gateTime',d['t']),0,.15)*d.get('hz',2))%1,
     sat(d['depth']*.01) if d['gate'] and c['echo'] and top['gate'] else 0.,float(d.get('hz',2)))
  # Use the gate's captured selection and pre-gate RGB, independent of the scenery palette.
  # Sample on the rig's phase wrap so a chase cannot change hue in the middle of a flash.
  phase,depth,hz=self.gate
  if not d['gate'] or not top['gate']:
   self.gateLast=None;self.gateLead=-1
  else:
   if self.gateLast is None:self.gateMask=d.get('gateMask',d['mask']) or d['mask'] or 255
   if self.gateLast is None or phase<self.gateLast or not depth:
    lights=d['light']
    ids=[i for i in range(len(lights)) if self.gateMask>>i&1]
    def strength(i):
     level,r,g,b=lights[i]
     return (level*max(r,g,b),i==self.gateLead)
    self.gateLead=max(ids,key=strength)
    row=lights[self.gateLead]
    self.gateColor=tuple(sat(v/255.) for v in row[1:4]) if max(row[1:4]) else rgb(c['primary'])
    if d['live'] and d.get('gateMask',self.gateMask) and not row[0]:self.gateColor=(0.,0.,0.)
   self.gateLast=phase if depth else None
  self.word=d.get('countdown',0)
  self.beat=beat%1;self.phrase=round(beat%8,2) if d['show'] else None
  audio=self.audio=d['audio'];bands=audio.get('bands',[0]*6)
  sens=c['sensitivity']*.01
  bass=max(bands[:2])*sens*c['bass']*.01
  self.bass=smooth(self.bass,bass,dt,27 if bass>self.bass else 115)
  hi=max(bands[4:])*sens*c['high']*.01
  self.hi=smooth(self.hi,hi,dt,19 if hi>self.hi else 74)
  self.section=audio.get('section','quiet')
  active=d['live'] or bool(d['show']);semantic=d['live']
  light=d['light'];lanes=d['lanes'];levels=[l[0]/255 for l in light]
  mean=sum(levels)/8
  loop=semantic and max(d['loops'])>=0
  score=d.get('score') if semantic else None
  self.loopName=score['name'] if score else ''
  pulse=semantic and bool(d['pulse'])
  chase=semantic and (loop or any(l[0] not in (0,6) for l in lanes))
  colour=semantic and (loop or any(l[5]>=2 for l in lanes))
  sweep=active and (bool(d['show']) or any(l[6] for l in lanes[:4]))
  pan=sum(p[0] for p in d['aim'])/120;tilt=sum(p[1] for p in d['aim'])/180
  building=semantic and any(l[4] for l in lanes)
  roll=sat((d['division']+1)/4) if pulse else 0
  buildup=max(audio.get('build',0),(.38 if pulse else .8) if building else 0.,roll)
  manualDrop=False
  for at,k,x in d['events']:
   if at>t or at<=self.onset:continue
   self.onset=at
   if k=='drop' and semantic:self.drop=at;manualDrop=True
  # A build roll, scripted phrase or playback owns its release. Ignore false drops from vocal pickups.
  protected=d['show'] or building or (pulse and d['division']>0) or (score and score['gesture']=='charge')
  drop=max(sat(1-(t-self.drop)/.92),0 if protected else audio.get('drop',0))
  if score:
   beat=score['beat']+clamp(t-d['t'],0,.10)*d['bpm']/60*2**(d['loopRate']-2)
   self.beat=beat%1
   self.phrase=beat%8
   prog=(beat%(4*score['bars']))/(4*score['bars'])
   if score['gesture']=='charge' or score['index'] in (4,23):buildup=max(buildup,prog*score['energy'])
   if score['gesture']=='impact' or (score['index'] in (8,11,23) and score['part']==(3 if score['index']==8 else 7)):
    drop=max(drop,sat(1.-(beat%(4*score['bars']))/1.35),sat(1.-score['age']/.65))
  if d['show']:
   # Launch-relative designed cues. The Web API reports running/stopped, not playhead time.
   sec=d['elapsed']
   cuts=(54.793,152.126) if d['show']==61 else (65.056,164.153)
   for cut in cuts:
    if 0<=sec-cut<1.4:drop=max(drop,1.-(sec-cut)/1.4)
    if -12.<sec-cut<0:buildup=max(buildup,sat((sec-cut+12.)/10.))
   if mean<.025:self.section='break'
  self.bar=beat/4.
  self.charge=max(self.charge*math.exp(-dt/4.5),buildup)
  cue=bool(score and score['gesture']=='impact' and score['serial']!=self.lastCue)
  if score:self.lastCue=score['serial']
  scored=bool(d['show'] and any(0<=d['elapsed']-v<.35 for v in cuts))
  candidate=drop>.58 and (self.charge>.33 or self.level>=4 or scored or (score and score['gesture']=='charge'))
  if manualDrop or cue or scored and self.age-self.lastHero>1. or (candidate and self.age-self.lastHero>22 and not self.black):
   self.lastHero=self.age;self.charge=0.
  age=self.age-self.lastHero
  self.impact=math.exp(-age*2.35)
  self.reveal=sat(1-math.exp(-age*5.2))*sat((7.5-age)/3.2)
  self.tension=smooth(self.tension,buildup if age>3.5 else 0,dt,240 if age>3.5 else 135)
  self.rest=smooth(self.rest,float(self.section in ('quiet','break')),dt,1260)
  self.openness=sat(.3+.59*self.energy+.22*self.reveal-.17*self.tension)
  self.stage='Release' if age<1.6 else 'Sustain' if age<6 else 'Suspension' if self.tension>.77 else 'Build' if self.tension>.32 else 'Rest' if self.rest>.55 else 'Groove'
  if drop>.4:self.section='drop'
  elif buildup>.54:self.section='build'
  strong=bool(d['gate'])
  accent=bool(semantic and d['hit'])
  if accent and t-self.armed>=.50:self.armed=t
  flash=float(0<=t-self.armed<.092)
  crest=d['crest'] if pulse else max([levels[i] for i,l in enumerate(lanes) if l[0]==6 and semantic] or [0])
  if score:crest=max(crest,max(score['notes']))
  self.source=self.loopName or ('QLC+ channel data' if d['show'] else 'Live desk' if semantic else 'Standby')
  values=dict(pulse=crest,chase=max(levels)-min(levels) if chase else 0,sweep=float(sweep),
   build=buildup,drop=drop,accent=flash*accent,strobe=self.gate[1]*.45,
   bass=bass,treble=hi,colour=float(colour),dimmer=(mean-1 if active else 0),laser=float(semantic and d['laser']),
   scatter=max(levels) if semantic and any(l[0]==5 for l in lanes) else 0)
  self.fx=[k for k,v in values.items() if abs(v)>.04 and k not in ('bass','treble')]
  if strong and 'strobe' not in self.fx:self.fx.append('gate')
  energy=sat(audio.get('energy',0)*.79+.19*audio.get('onset',0)+.26*mean*active+.25*buildup+.42*drop+.11*chase+.1*loop)
  self.energy=smooth(self.energy,energy,dt,440 if energy>self.energy else 2350)
  e=self.energy*4.6+c['bias']
  if e>self.level+.08 or e<self.level-1.08:self.level=clamp(int(e)+1,1,5)
  if age<2.6:self.level=5
  else:self.level=min(self.level,4)
  sync=c['sync']*.01
  self.light4=tuple(sat((levels[j]+levels[4+j])*.8) if active else .26+.11*math.cos(self.t*1.35+j) for j in range(4))
  # Carry the four rig columns into the material, with a quick rise and a softer tail.
  old=getattr(self,'columns',(0.,)*4)
  self.columns=tuple(smooth(a,b,dt,38 if b>a else 145) for a,b in zip(old,self.light4 if active else (0.,)*4))
  self.columnGain=sync*(c['direction']*.01)
  self.aim4=tuple(clamp(x[0]/42,-1.,1.)*sync*c['direction']*.01 if semantic or d['show'] else 0. for x in d['aim'])
  mix=[0.]*4
  for k,v in values.items():
   row=c['mapping'][k];prev=self.env.get(k,0)
   self.env[k]=amp=smooth(prev,v,dt,row[4] if abs(v)>abs(prev) else row[5])
   for j in range(4):mix[j]+=row[j]*amp*.01*(1 if k in ('bass','treble') else sync)
  self.layers=[k for k,n in self.env.items() if abs(n)>.06 and any(c['mapping'][k][:4])]
  if d['show']:self.fx=['DMX • inferred']
  # Land the geometric crest on the beat. A short pickup closes the seam
  # between repeated strokes. Hard accents and the gate retain their own edges.
  pickup=min(.21,.045*d['bpm']/60*(2**(d['loopRate']-2) if score else 1))
  fall=.5+.5*math.cos(math.pi*min(1,self.beat/.54))
  rise=.5+.5*math.cos(math.pi*min(1,(1-self.beat)/pickup))
  self.kick=max(smooth(self.kick,bass*audio.get('kick',0),dt,21 if bass>self.kick else 59),
                (rise+fall)*c['beat']*.01)
  impulse=sat(self.env['drop']*sync+.5*self.kick+.44*self.env['pulse']*sync)
  self.drive=smooth(self.drive,impulse,dt,24 if impulse>self.drive else 93)
  self.gain=clamp(1+mix[0]+self.kick*.11,.01,1.35)
  if semantic:self.gain*=1.-sync*.55*(1.-sat(mean*8))
  if d['show']:
   # Native channel polling can still describe the preceding dark frame
   # at a scored cut. Take the four wall hits from the transport clock.
   # The independent blackout, stale-data and master gates always win.
   timed=c['auto'] and d.get('songNext') is not None
   landing=timed and any(0<=sec-cut<.15 for cut in cuts)
   silence=timed and any(-.1<=sec-cut<0 for cut in cuts)
   self.gain*=1.-sync*(1.-max(sat(mean*12),float(landing)))
   if silence or (c['auto'] and (not d['gm'] or not (any(levels) or landing))):self.black=True
  scale=1+min(.52,mix[1]+mix[3]+self.kick*.05)
  self.size=smooth(getattr(self,'size',scale),scale,dt,33 if scale>getattr(self,'size',scale) else 88)
  self.ratio=self.size
  self.detail=sat(c['complexity']*.01+.2*self.env['build']*sync+(.22*(self.energy-.4) if c['auto'] else 0))
  self.t+=dt*c['speed']*.01*(.68+.46*self.energy if c['auto'] else .92)*clamp(1+mix[2],.1,2.4)*(1+sync*(clamp(d['bpm']/120*2**((d['loopRate'] if loop else d['rate'])-2),.5,2)-1))
  self.x=smooth(getattr(self,'x',0),clamp(pan,-1,1)*.34,dt,65)
  self.y=smooth(getattr(self,'y',0),clamp(tilt,-1,1)*.21,dt,65)
  amount=self.env['sweep']*sync*c['direction']*.01
  # Translate the chase centroid and divergent pan even for mirrored symmetric sweeps.
  delta=(d['aim'][3][0]-d['aim'][0][0])/150
  centre=sum((i%4-1.5)*l for i,l in enumerate(levels))/max(.1,sum(levels))
  self.ratio*=1+clamp(delta,-1.,1.)*.12*amount
  self.balance=smooth(self.balance,centre,dt,65)
  self.offset=(amount*self.x+.16*self.balance*self.env['chase']*sync*c['direction']*.01+.095*c['camera']*.01*math.sin(self.t*.57),amount*self.y+.063*c['camera']*.01*math.sin(self.t*.88))
  # Choreography follows the same signed path, eighth notes and motion size as the fixture score.
  x=y=zoom=turn=0.
  if score:
   mode=score['gesture'];notes=score['notes']
   side=sum((j%4-1.5)*v for j,v in enumerate(notes))/max(.05,sum(notes))
   hit=max(notes);direction=score['sign'];a=beat*math.pi/2
   stroke=math.sin(a)*direction;arc=math.cos(a)
   # A held charge radiates out on the last stroke, then returns to zero.
   release=.5-.5*math.cos(math.pi*sat((1.-prog)*4*score['bars']))
   pressure=prog*release
   if mode=='cross':turn=.23*stroke;zoom=.08*arc*arc
   elif mode=='bounce':x=.26*side;y=.1*math.sin(2*a)
   elif mode=='step':y=.18*side;x=.24*side
   elif mode=='orbit':turn=.45*stroke;x=.14*stroke;y=.14*arc
   elif mode=='rush':x=.17*side;zoom=.13*hit+.12*pressure
   elif mode=='impact':zoom=.23*hit;turn=.11*side
   elif mode=='charge':zoom=.18*pressure;turn=.24*stroke*pressure
   elif mode=='pump':zoom=.27*hit
   elif mode=='wave':y=.16*stroke;turn=.09*side
   elif mode=='lift':y=-.18*arc;zoom=.17*hit
   travel=score['size']*sync*c['direction']*.01
   x*=travel;y*=travel;turn*=travel;zoom*=score['size']*sync
  elif d['show']:
   # Faded passes the lead from fan to lift. WINSON travels through the
   # mirrored centre on alternating phrases. Use the actual spot readback.
   panSpan=(d['aim'][3][0]-d['aim'][0][0])/38
   lift=(d['aim'][1][1]+d['aim'][2][1]-30)/25
   direction=sync*c['direction']*.01
   if d['show']==61:
    y=.115*clamp(lift,-1,1)*direction
    zoom=.13*clamp(panSpan,-1,1)*direction
   else:
    turn=.085*math.sin(math.pi*beat/4)*direction*sat(self.energy+self.tension)
    zoom=.085*abs(panSpan)*direction
  self.loopMotion=tuple(smooth(p,n,dt,52 if score else 63 if d['show'] else 160) for p,n in zip(self.loopMotion,(x,y,zoom,turn)))
  x,y,zoom,self.spin=self.loopMotion
  self.offset=(self.offset[0]+x,self.offset[1]+y);self.ratio*=1.+zoom
  self.chase=self.env['chase']*sync*c['direction']*.012
  if d['show']:self.chase=(max(levels)-min(levels))*sync*c['direction']*.012
  self.spatial=(1 if d['show'] else self.env['colour'])*c['follow']*c['tint']*.009*sync
  self.groups=[];new=[]
  for key,code in [('regionL','primary'),('regionR','secondary')]:
   base=rgb(c[code]);ids=[i for i in range(8) if c[key]>>i&1]
   col=tuple(sum(light[i][j]*max(.02,levels[i]) for i in ids)/(255*sum(max(.02,levels[i]) for i in ids)) for j in [1,2,3])
   target=blend(base,col,c['tint']*.01*c['follow'] if active else 0)
   new.append(target)
   for i in ids:
    self.groups.append((*blend(base,tuple(x/255 for x in light[i][1:]),c['tint']*.01*c['follow'] if active else 0),levels[i] if active else .5))
   self.groups.extend([self.groups[-1]]*(8-len(ids)))
  self.pal=[blend(a,b,1-math.exp(-1000*dt/max(10,c['mapping']['colour'][4]))) for a,b in zip(self.pal or new,new)]
  # Sample the two group spans evenly, independent of how many fixtures each contains.
  self.groups=[self.groups[side*8+int(i*c[k].bit_count()/8)] for side,k in enumerate(['regionL','regionR']) for i in range(8)]
  if self.current<0 or d['take']!=self.seq:
   self.previous=self.current if self.current>=0 else c['live'];self.seq=d['take']
   self.current=d['c']['live'];self.start=self.age if self.previous!=self.current else -10
   self.span=d['c']['duration']*.001;self.transition=d['c']['transition'];self.since=self.age
  self.phase=sat((self.age-self.start)/self.span)
  if self.transition==7:self.phase=1.
  if self.age-self.since<.08 or self.current<0 or self.age<.2:
   self.family=int(d['bpm']<120 or c['style']==4 or (self.level<=2 and self.pal[0][0]>self.pal[0][2]))
  self.next=d['songNext'] if d.get('songNext') is not None else self.choose(d)
  if not d['show'] and not score and c['auto'] and not c['hold'] and not self.black and self.age-self.since>=c['residence'] and top['waiting']<0:
   if self.stage not in ('Release','Suspension','Sustain') and (self.section in ('build','break') or self.age-self.since>c['residence']*(1.55-.42*self.energy)):
    self.pick=self.next

