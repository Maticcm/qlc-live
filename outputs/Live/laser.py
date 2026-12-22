"""Red fan for Capture Student only. No projector commands or network transport."""
from math import sin, cos, pi, tau, floor
from engine import clamp
from autoloops import BOOK, accent, smooth

NAMES = ['Fan','Breathe','Wave','Scissor','Sweep','Chase','Bloom','Arch','Twist','Volley','Rise','Bounce']
# One shape per musical bar. Long arrangements use the same phrase boundaries
# as their lighting scores. A dash reserves negative space for the other layers.
SCORES = {
 'Crossfire':'Scissor Volley',
 'Ricochet':'Bounce',
 'Domino':'Chase Sweep',
 'Tornado':'Twist Wave Arch Twist',
 'Overdrive':'Rise Volley Breathe Scissor Bloom Twist Bounce Fan',
 'Collision':'Breathe Bloom',
 'Ping Pong':'Volley Bounce',
 'Polyrhythm':'Wave Chase Twist Volley',
 'Reactor':'Arch Rise Wave Breathe Chase Bounce Scissor Bloom',
 'Drop Attack':'Bloom Fan Scissor Rise',
 'Duality':'Volley Scissor Volley Twist',
 'Final Boss':'Arch Rise Scissor Volley Sweep Chase Sweep Bounce Twist Wave Rise Breathe - Arch Bloom Fan',
 'Sidechain':'Breathe',
 'Gallows':'Arch Scissor',
 'Velvet Rope':'Sweep Wave Sweep Arch',
 'Stairwell':'Chase Rise',
 'Backspin':'Twist Sweep Twist Bounce',
 'Heatwave':'Wave Breathe Wave Scissor',
 'Cut Glass':'Scissor',
 'Aftershock':'Bloom Rise',
 'Slipstream':'Chase Sweep Chase Wave',
 'Switchback':'Bounce Twist Bounce Scissor',
 'Cathedral':'Arch Rise Breathe Arch Fan Rise Bloom Arch',
 'Last Train':'Bounce Chase Rise Bloom Sweep Chase Volley Sweep Scissor Twist Wave Breathe Scissor Volley Bloom Fan',
}
CUES = [tuple(NAMES.index(name) if name!='-' else -1 for name in SCORES[key].split()) for key,*_ in BOOK]
assert all(len(row)==item[1] for row,item in zip(CUES,BOOK))

def init(s):
 s.update(laserNames=NAMES,laserMode=1,laserPattern=0,laserOn=False,laserCue=-1,
          laserSource=-1,laserLevel=82,laserWidth=78,laserSpeed=2,laserReverse=0,laserRays=[])

def control(m,k,x):
 s=m.s
 if k=='laserPreview':k,x='laserMode',2 if x else 0
 if k=='laserMode' and type(x)==int and 0<=x<=2:
  if x==2 and (not m.armed or not m.v[10] or m.v[14] or not m.v[15] or s['show']):return
  s['laserMode']=x
  if x==1:m.laserCut=-1
 elif k=='laserPattern' and type(x)==int and 0<=x<len(NAMES):
  s[k]=x
  control(m,'laserMode',2)
 elif k in ('laserWidth','laserLevel','laserReverse','laserSpeed') and type(x)==int:
  s[k]=clamp(x,0,{'laserReverse':1,'laserSpeed':4}.get(k,100))
 m.push.set()

def cut(m):
 s=m.s
 # Blackout cannot resurrect a manual cue or an old loop. A fresh launch
 # can drive Auto again. Explicit Off stays off across new launches.
 if s['laserMode']==2:s['laserMode']=0
 m.laserCut=m.auto.serial
 s.update(laserOn=False,laserCue=-1,laserSource=-1,laserRays=[])

def shape(p,t,j):
 # j runs from -3 to 3 across the fan. Returns azimuth, elevation and light.
 x=j/3
 a=abs(x)
 y=0.
 w=1.
 swing=cos(pi*t)
 arc=sin(.5*pi*t)
 if p==1:x*=.67+.40*swing
 elif p==2:y=.95*sin(.5*pi*t-j*.73)
 elif p==3:
  side=1 if j%2 else -1
  x*=.30+.68*side*swing
  y=.52*side*arc
  w=.35+.65*abs(swing)
 elif p==4:
  x=.50*x+.58*arc
  y=.36*cos(.5*pi*t)
 elif p==5:
  d=(2*t-(j+3)*.5)%4
  w=.055+.945*(1-smooth(d/1.48)+smooth((d-3.72)/.28))
  y=.55*w-.22
 elif p==6:
  h=t%2
  x*=.26+.85*smooth(h/1.4)*(1-smooth((h-1.42)/.58))
  w=.09+.91*(1-smooth((h-.58*a-.16)/1.2))*(1-smooth((h-1.36)/.5))+.91*smooth((h-1.86)/.14)
  y=.72*(1-a)*sin(pi*h*.5)**2
 elif p==7:
  y=.92-1.6*a*a+.14*arc
  w=.5+.5*cos(.5*pi*t-a*pi)**2
 elif p==8:
  x*=cos(.5*pi*t)
  y=j/3*sin(.5*pi*t)
 elif p==9:
  w=.08+.92*(.5+.5*(1 if j<0 else -1)*swing) if j else .28
  y=x*.58*swing
 elif p==10:
  y=.95*cos(.5*pi*t)
  x*=.82+.19*arc
 elif p==11:
  w=.045+.955*(1-smooth(abs(x-swing)*1.6))
  x*=.85
  y=.43*arc
 return x,y,w

def render(m,now,out):
 s=m.s
 # These are virtual optics on the loopback universe. The native Wookie
 # stays at 0, including its mode channel. The proxy uses 321-474 only.
 out.update(dict.fromkeys(range(301,310),0))
 ready=bool(s.get('outputRoute','Art-Net')=='Art-Net' and m.preview and m.armed and m.v[10] and m.v[15] and not m.v[14] and not s['show'])
 if not ready and s['laserOn']:cut(m)
 auto=s['laserMode']==1
 item=None
 if ready and auto:
  item=max((a for i,a in enumerate(m.auto.prev) if a and a[2]>m.laserCut
            and not (s['mute']>>i&1) and (not s['solo'] or s['solo']>>i&1)),
           key=lambda a:a[2],default=None)
 p=s['laserPattern'] if ready and s['laserMode']==2 else -1
 k=-1
 intensity=s['laserLevel']/100
 width=.20+1.02*s['laserWidth']/100
 reverse=bool(s['laserReverse'])
 t=m.laserClock
 if item:
  k=item[0]
  b=m.auto.position(item)+4*s['loopPhase']/100
  bar=floor(b/4)%BOOK[k][1]
  part=bar*len(BOOK[k][4])//BOOK[k][1]
  p=CUES[k][bar]
  reverse ^= bool(s['loopReverse'])
  t=b
  width*=.38+.81*s['loopSize']/100
  intensity*=s['loopEnergy']/100
  # The same accent envelopes as the spot row, including doubled fills.
  notes=[accent(k,b,i,reverse,bar,part)[0] for i in range(4)]
  if k in (4,8,11,23):
   intensity*=.56+.44*(bar+1)/BOOK[k][1]
  if k in (9,19) and bar==BOOK[k][1]-1:
   intensity*=1-smooth((b%4-1.65)/.35)
  if k==5 and bar==1:intensity*=1-smooth((b%4-2.85)/.55)
  if k==13 and bar==0:intensity*=1-smooth((b%4-1.3)/.65)
  if k==11 and bar==13:intensity*=smooth((b%4)/3)
  # Fade only on a new launch, never on a bar change.
  fade=next((m.auto.fade[i] for i,a in enumerate(m.auto.prev) if a==item and m.auto.fade[i]),None)
  if fade and fade[1]:intensity*=.35+.65*smooth((now-fade[0])/fade[1])
 if p<0:intensity=0.
 intensity*=m.v[15]/255*m.wall.c["overall"]/100
 rays=[]
 for j in range(-3,4):
  x,y,w=shape(p,t,-j if reverse else j)
  if item:
   # Morph the virtual fan into the next shape before the bar line.
   # Never carry a lit ray into a written rest or a blackout.
   following=CUES[k][(bar+1)%len(CUES[k])]
   if p>=0 and following!=p and b%4>3.32:
    f=smooth((b%4-3.32)/.68)
    if following<0:w*=1-f
    else:
     a,z,g=shape(following,t,-j if reverse else j)
     x+=f*(a-x);y+=f*(z-y);w+=f*(g-w)
   u=(j+3)*.5
   n=int(u)
   gain=notes[n] if u==n else (notes[n]+notes[n+1])*.5
   w*=.35+.65*gain
  pan=round((129.65+clamp(x*width,-1.3,1.3)*8.55)*256)
  tilt=round((229+6.6*y)*256)
  dim=round(clamp((110,144,207,250)[abs(j)]*w*intensity))
  base=321+(j+3)*22
  # The seven unpatched Alpha Beam channels bypass the QLC dimmer master.
  for offset,value in enumerate((255,0,0,0,255,dim,0,0,0,0,0,0,0,0,128,pan>>8,pan&255,tilt>>8,tilt&255)):
   out[base+offset]=value
  rays.append([round(x*width,3),round(y,3),dim])
 s.update(laserCue=p,laserSource=k,laserOn=any(r[2] for r in rays),laserRays=rays)

