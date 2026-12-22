from pathlib import Path
import sys,json,math
P=Path(__file__).parent
sys.path.insert(0,str(P.parent/'QLC DJ'))
from showfile import *
R=load(P.parent/'Faded/Faded Spot.qxw')
E=R.find('Engine')
# Keep CMY filters independent of the intensity master on the four spots.
for fixture in E.findall('Fixture'):
 if fixture.findtext('Model')=='VL3000 Spot' and fixture.find('ForcedLTP') is None:
  node(fixture,'ForcedLTP','8,9,10')
for f in E.findall('FixtureGroup'):E.remove(f)
laser=node(E,'Fixture')
for k,v in {'Manufacturer': 'Cameo', 'Model': 'Wookie series', 'Mode': '9 Channel (150G/200R/600B)', 'ID': '301', 'Name': 'Wookie 200 R - Center', 'Universe': '0', 'Address': '300', 'Channels': '9'}.items():node(laser,k,v)
E.find('.//Source').text='../Faded/Faded.wav'
def channels(vals):
 h=list(map(int,vals.split(',')))[1::2]
 tilt=round(32768+(256*h[2]+h[3]-32768)*265/270)
 r,g,b=h[4:7]
 spot=[h[9],h[0],h[1],tilt//256,tilt%256,128,24,0,255-r,255-b,255-g]+[0]*10+[255,0]
 return ','.join(f'{k},{z}' for k,z in enumerate(spot))

win=load(P.parent/'Save The World/Save The World RGB.qxw').find('Engine')
win.find('.//Source').text='../Save The World/Save The World.wav'
for f in win.findall('Function'):
 for a in f.iter():
  for k in (['ID'] if a.tag in ('Function','ShowFunction') else [])+['SceneID','BoundScene']:
   if k in a.attrib:a.set(k,str(int(a.get(k))+100))
  if a.tag=='FixtureVal' and int(a.get('ID')) in range(101,105):a.text=channels(a.text)
  if a.tag=='Step':
   parts=a.text.split(':')
   for j in (1,3,5,7):parts[j]=channels(parts[j])
   a.text=':'.join(parts);a.set('Values','108')
 E.append(f)
C=R.find('VirtualConsole');C.clear()
page=node(C,'Frame',Caption='Live',ID=0)
ids=[101,103,104,102,203,201,202,204]
groups={'Spots':range(4),'PAR':range(4,8),'Inner':[1,2,5,6],'Outer':[0,3,4,7],'Left':[0,1,4,5],'Right':[2,3,6,7]}
groups.update(Odd=[0,2,4,6],Even=[1,3,5,7],All=range(8))
for i,(k,g) in enumerate(groups.items()):
 a=node(E,'FixtureGroup',ID=i);node(a,'Name',k);node(a,'Size',X=4,Y=2)
 for j in g:node(a,'Head',0,X=j%4,Y=j//4,Fixture=ids[j])
bg='101621';muted='9db2c9';white='eef4ff'
def title(i,n,x,y,w,h=31,col=muted,size=11,b=bg):widget(page,'Label',i,n,(x,y,w,h),b,col,size)
buttons={};sliders={};defaults={}
def pad(i,n,x,y,w,h,col,action='Toggle',parent=page,fg=white,values=None,size=11):
 fn=NO_FUNCTION
 if action in ('Flash','Toggle'):
  fn=i
  scene(E,i,n,values or {101:{22:0}},300 if values else 0)
 button(parent,i,n,(x,y,w,h),fn,action,background=col,foreground=fg,size=size)
 buttons[i]=n
def fader(i,n,x,y,w,h,col,v,mode='Level',exact=False):
 a=slider(page,i,n,(x,y,w,h),mode,value=v,background=col,size=10)
 if exact:a.find('SliderMode').set('ValueDisplayStyle','Exact')
 sliders[i]=n;defaults[i]=v
def frame(i,x,y,w,h):
 a=widget(page,'SoloFrame',i,'',(x,y,w,h),bg)
 for k in ['AllowResize','ShowHeader','ShowEnableButton','Collapsed','Disabled']:node(a,k,'False')
 return a
title(1,'Open with Start Live.cmd for performance controls',20,10,1060,85,'61eed0',18)
pad(10,'LIVE',20,120,240,100,'146756')
pad(13,'STOP ALL',280,120,240,100,'823743','StopAll')
pad(14,'BLACKOUT',540,120,240,100,'a92646','Blackout')
fader(15,'Grand master',810,120,200,330,'233f44',255,'GrandMaster')
rgb=['ffffff','ff1733','1556ff','00eaff','ff961c','8d37ff','ff18a9','10ef75']
names=['White','Red','Blue','Cyan','Amber','Violet','Magenta','Green']
colors=['dce6f0','a32f48','204bad','08788e','bc6a19','603bab','a33179','147150']
looks=['Atmosphere','Vocal','Breakdown','Build','Drop','Peak','Cinema','Hard techno','Tech house','EDM','Minimal','Outro']
poses=['Straight','Wide fan','Narrow','Cross','Focus','Ceiling','Left','Right','Offset']
moves=['Sweep','Oppose','Orbit','Figure 8','Wave','Ripple','Expand','Scissors','Lift']
beats=['L  /  R','In  /  Out','Forward','Reverse','Scatter','Pulse','Bounce','Pairs','Roll']
pairs=['Glacier','Sunset','Lagoon','Neon','Flame','Halo','Ultraviolet','Jade']
duo=[[3,2],[4,1],[7,3],[6,2],[1,4],[0,4],[5,6],[3,7]]
scale=float(sys.argv[1]) if len(sys.argv)>1 else 1.395
for a in C.iter('WindowState'):
 for k in ('X','Y','Width','Height'):a.set(k,str(round(int(a.get(k))*scale)))
for a in C.iter('Font'):
 f=a.text.split(',');f[1]=str(round(int(f[1])*scale*.94));a.text=','.join(f)
node(node(C,'Properties'),'Size',Width=round(1705*scale),Height=round(905*scale))
save(R,P/'Live.qxw')
from score import migrate
migrate(P/'Live.qxw',P/'Live.qxw')
cfg=dict(buttons=buttons,sliders=sliders,defaults=defaults,ids=ids,colors=rgb,pairs=duo,looks=looks)
(P/'console.json').write_text(json.dumps(cfg,indent=2))


