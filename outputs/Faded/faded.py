"""Generate Afterimage from the 212.427s FLAC. No playback engine."""
import numpy as np,soundfile as sf,csv,sys,xml.etree.ElementTree as ET
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import find_peaks
out=Path(__file__).resolve().parent
audio=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Alan Walker - Faded.flac')
y,s=sf.read(audio,dtype='int16')
assert s==44100 and y.shape==(9368016,2),y.shape
sf.write(out/'Faded.wav',y,s,subtype='PCM_16')
x=y.mean(1)/32768
# Positive spectral change in three registers, 5 ms spacing
m=[]
for i in range(0,len(x)-2048,220):
 f=abs(np.fft.rfft(x[i:i+2048]*np.hanning(2048)))
 m.append([np.linalg.norm(f[a:b]) for a,b in [(1,6),(10,95),(150,660)]])
m=np.array(m);times=np.arange(len(m))*220/s+.023
flux=np.maximum(0,np.diff(m,axis=0))
t=np.arange(5311)*.04;B=2/3;zero=.126
beat=lambda k:zero+k*B
names=['Glass','Shadow','Where','Undertow','Held breath','Ice','Signal','Shallows','Deeper','Alive','Flare','Air','Sunrise','Afterimage','Glass reprise']
ks=[0,16,48,64,78,82,114,146,178,194,210,226,228,260,292]
starts=[0]+[beat(k) for k in ks[1:]]
frames=[round(v*25) for v in starts]+[len(t)]
events=[]
def cue(v,sound,move,confidence='designed'):
 events.append((round(v,3),names[max(0,np.searchsorted(starts,v+.002,side='right')-1)],sound,move,confidence))
def ramp(x):
 z=np.clip(x,0,1);return z*z*(3-2*z)
def env(a,b,w):return ramp((t-a+w)/w)-ramp((t-b+w)/w)
def hit(d,j,v,g,decay):
 u=t-v;d[:,j]+=g*ramp((u+.082)/.082)*np.exp(-np.maximum(u,0)/decay)
# Each row sets the outer beam, inner beam, floor, and underlying levels.
palette=[
('789fff','b0eaff','2422ab',8,8),('6473ff','c69aff','4a279c',34,32),
('63dfff','ccedff','0057b7',66,52),('9384ff','ff9ece','88216f',86,65),
('8ac8ff','ffe9de','291564',20,15),('00daff','96fbff','0048e5',123,99),
('779aff','efb5ff','5321cd',129,102),('c3a6ff','6083ff','202098',29,28),
('24ebdc','aefaff','006e98',64,51),('818bff','f9c2ff','6321ab',80,67),
('ff5b67','ffca94','a51a45',97,79),('ff9382','ffddaa','501448',21,19),
('ffa246','ffdeac','cc222b',145,111),('ff6997','8aeaff','4e27be',141,104),
('8aaaff','c4eaff','282595',9,10)]
N=len(t);H=np.zeros((N,4));P=H.copy();C=np.zeros((N,8,3))
for i,(a,b,c,h,p) in enumerate(palette):
 w=env(starts[i],starts[i+1] if i<14 else 215,.28)
 H+=w[:,None]*h;P+=w[:,None]*p
 C+=w[:,None,None]*np.array([list(bytes.fromhex(r)) for r in [a,a,b,b,c,c,c,c]])
 cue(starts[i],'Section',names[i])
order=[0,2,3,1]
# Distinct note attacks, not a level follower
for i in (0,1,2,3,5,6,7,8,9,10,12,13,14):
 a=starts[i];b=starts[i+1] if i<14 else 204
 piano=i in (0,14);drop=i in (5,6,12,13)
 z=flux[:,1]+(.08 if drop else .025)*flux[:,2]
 z=z*((times[:-1]>=a)&(times[:-1]<b))
 peaks=find_peaks(z,distance=44 if piano or drop else 76,prominence=np.percentile(z[z>0],87))[0]
 if not len(peaks):continue
 for j,q in enumerate(peaks):
  v=times[q];f=order[(j if i<7 else 3-j)%4]
  g=min(1,z[q]/np.percentile(z[peaks],75))
  if piano:
   hit(H,f,v,115*g,.45);hit(P,f,v+.13,59*g,.48)
  elif drop:hit(P,f,v,49*g,.25)
  else:hit(H,f,v,68*g,.46);hit(P,f^1,v+.22,38*g,.4)
  cue(v,'Piano' if piano else 'Melodic edge' if drop else 'Voice / midrange','PAR '+str(201+f) if drop else 'Head '+str(101+f),'candidate')
# Shape the questions and leave room for their answer.
for k in [48,56,64,72,178,186,194,202,210,218]:
 u=t-beat(k);w=env(beat(k),beat(k+7),.38)
 H[:,0:2]*=(1-.63*w*np.cos(u*np.pi/(8*B))**2)[:,None]
 H[:,2:]*=(1-.53*w*np.sin(u*np.pi/(8*B))**2)[:,None]
 cue(beat(k),'Call','Inner pair hands to wings')
for k in (64,210):
 w=env(beat(k),beat(k+14),.32)*ramp((t-beat(k))/(14*B))
 H[:,:2]*=(1-.80*w)[:,None];H[:,2:]+=w[:,None]*65
for k in [82,228]:
 for j in range(64):
  v=beat(k+j);f=(j//2)%2
  for h in (2*f,2*f+1):hit(H,h,v,53 if j%8 else 86,.32)
  hit(P,(j//2)%2+2,v+.02,36,.31)
  cue(v,'Kick grid','Wings' if not f else 'Centre','grid')
  if j%2:
   win=np.where(abs(times[:-1]-v)<.065)[0];q=win[np.argmax(flux[win,2])]
   hit(P,j//2%2,times[q],34,.26);cue(times[q],'High percussion','Mid-floor answer','candidate')
# One primary axis per pair. Half beat reversals, expanding into long 2-beat sweeps.
pan=np.zeros_like(H);el=pan+14
for i,k in enumerate(ks):
 end=starts[i+1] if i<14 else 214
 u=(t-starts[i])/B;w=env(starts[i],end,.47)[:,None]
 rev=-1 if i>=7 else 1
 v=np.zeros_like(H);e=v+14;side=np.array([-1,1,-1,1])
 for j in range(4):
  phase=rev*order.index(j)*.5
  if i in (0,14,1,7):
   v[:,j]=side[j]*(3-6*np.cos(np.pi*u/8))
   e[:,j]=16-5*np.cos(np.pi*(u-phase)/(2 if i in (1,7) else 3))
  elif i in (3,10):
   if j<2:v[:,j]=side[j]*(4+12*np.cos(np.pi*u))
   else:e[:,j]=17-6*np.cos(2*np.pi*u)
  elif i in (5,6,12,13):
   
   # Alternate the moving axis on eight counts using a continuous exchange.
   r=(.5+.5*np.tanh(3*np.cos(np.pi*(u-4)/8)))*1.
   if (i%2==0)!=(j<2):r=1-r
   width=14 if i>=12 else 11
   v[:,j]=side[j]*(3+rev*r*width*np.cos(np.pi*u))
   e[:,j]=17+(1-r)*6*np.cos(2*np.pi*(u-(phase*.5 if i in (6,13) else 0)))
  elif i in (4,11):
   v[:,j]=-side[j]*6;e[:,j]=16+5*np.cos(u*np.pi)
  else:
   v[:,j]=side[j]*(3+10*np.cos(np.pi*u/4))
   e[:,j]=18-7*np.cos(np.pi*(u-phase))
 pan+=w*v;el+=w*(e-14)
# Score the lead by ear-informed register and spectral agreement on both returns.
# Eb minor. MIDI numbers here are upper partials, not an isolated stem.
from scipy.interpolate import PchipInterpolator
notes=np.array([78,80,82,83,85,87,89,90])
freq=440*2**((notes-69)/12)
def spectrum(a):
 b=x[round(a*s):round(a*s)+5200]
 m=abs(np.fft.rfft(b*np.hanning(len(b)),16384))
 def band(ff):return np.array([max(m[int(v*.979*16384/s):int(v*1.022*16384/s)+1]) for v in ff])
 return band(freq)+.4*band(freq*.5)+.25*band(freq*2)
# Selected phrase attacks from each bar. Leave rests in the sustained lead.
rhythm=['01357','013567','013567','013567','013567','01357','0123457','0134567',
        '01357','134567','01357','0134567','01357','134567','01357','0134567']
mel=[]
def path(ts,outer,inner,role):
 a=ts[0];b=ts[-1];w=ramp((t-a+.51)/.51)*ramp((b+.48-t)/.48)
 for j in range(4):
  lateral=(j<2)==role
  v=PchipInterpolator(ts,outer if lateral else inner)(np.clip(t,a,b))
  pan[:,j]+=w*((side[j]*v if lateral else side[j]*2)-pan[:,j])
  el[:,j]+=w*((13 if lateral else v)-el[:,j])
  H[:,j]*=1+w*(.20 if not lateral else .06)
for base in [82,228]:
 ts=[];o=[];inn=[];last=None;rep=0
 for bar,mask in enumerate(rhythm):
  for step in sorted(set(map(int,mask))):
   nominal=beat(base+bar*4+step*.5)
   win=np.where(abs(times[:-1]-nominal)<.047)[0]
   v=times[win[np.argmax(flux[win,1])]]
   scores=[]
   for b in (82,228):
    z=nominal+(b-base)*B
    scores.append(spectrum(z+.03)+spectrum(z+.116)*.7)
   ident=int(np.argmax(np.minimum(*scores)+.33*np.mean(scores,axis=0)))
   pitch=notes[ident]
   rep=rep+1 if pitch==last else 0
   # Rise opens the fan and lifts the second pair. Rearticulation folds it back.
   q=(pitch-78)/11
   aim=11.2+11.5*q
   spread=-6+17*q
   if rep%2:
    aim=aim+(8 if aim<17 else -8)
    spread+=11 if spread<3 else -11
   elif last is not None and abs(aim-inn[-1])<3:
    aim=inn[-1]+(3.4 if pitch>last else -3.4)
    aim=np.clip(aim,10.7,24)
   if o:spread=np.clip(spread,o[-1]-12,o[-1]+12)
   if inn:aim=np.clip(aim,inn[-1]-10,inn[-1]+10)
   name=['Gb','Ab','Bb','B','Db','Eb','F','Gb'][ident]
   confidence='shared peak' if all(np.argmax(z)==ident for z in scores) else 'mixed'
   mel.append([round(v,4),base,bar+1,step+1,name,confidence,'outer' if base==82 else 'inner',round(spread,2),round(aim,2)])
   cue(v,'Lead contour '+name,'Rebound' if rep%2 else 'Resolve fan and lift',confidence)
   ts.append(v);o.append(spread);inn.append(aim);last=pitch
 path(ts,o,inn,base==82)
# Opening and closing keys steer a single row in opposite directions.
for low,high,rev in [(0,10.7,1),(194.84,204,-1)]:
 pts=[a[0] for a in sorted(events) if a[2]=='Piano' and low<=a[0]<high]
 for j in range(4):
  w=env(low+.52,high+.48,.52)
  u=np.arange(len(pts))
  v=16+5*np.cos((u-order.index(j)*rev)*np.pi/2)
  el[:,j]+=w*(PchipInterpolator(pts,v)(np.clip(t,min(pts),max(pts)))-el[:,j])
  pan[:,j]*=1-w
with (out/'Lead.csv').open('w',newline='') as f:
 wri=csv.writer(f);wri.writerow(['Seconds','Drop beat','Bar','Eighth','Lead pitch class','Evidence','Pan pair','Fan degrees','Other pair elevation']);wri.writerows(mel)


for a,b in [(10.42,10.76),(52.17,53.75),(54.54,54.80),(74.94,75.38),(97.25,97.72),(150.88,151.12),(151.81,152.126),(172.22,172.64),(194.61,194.90)]:
 for d in [H,P]:d*=(1-env(a,b,.15))[:,None]
 cue(a,'Breath','Lighting cut until %.3f'%b)
for d in [H,P]:d[:]=smooth(d,1.08,axis=0)*ramp(t[:,None]/.18)*(1-ramp((t[:,None]-202.4)/6))
for d,lim in [(pan,90),(el,55)]:
 for g in np.arange(1.1,4,.1):
  y=smooth(d,g,axis=0);speed=abs(np.diff(y,axis=0)).max()*25;acc=abs(np.diff(y,n=2,axis=0)).max()*625
  if speed<lim and acc<500:break
 print(g,speed,acc);assert speed<lim and acc<500
 d[:]=y
assert el.min()>10
A=np.zeros((N,8,11));A[:,:4,4:7]=C[:,:4];A[:,:4,8]=48;A[:,:4,9]=H;A[:,4:,0]=P;A[:,4:,1:4]=C[:,4:]
for j,d in [(0,65536*(1/3+pan/540)),(2,65536*(.5-(90+el)/265))]:
 words=d.round().astype(int);A[:,:4,j]=words//256;A[:,:4,j+1]=words%256
A=np.clip(A.round(),0,255).astype(int)
seq=[];timeline=[]
for i,name in enumerate(names):
 a,b=frames[i:i+2];color=palette[i][0]
 timeline.append(f'<ShowFunction ID="{40+i}" StartTime="{40*a}" Duration="{40*(b-a)}" Color="#{color}"/>')
 seq.append(f'<Function ID="{40+i}" Name="{i+1:02}   {name}" Type="Sequence" BoundScene="30"><Speed FadeIn="0" FadeOut="0" Duration="40"/><Direction>Forward</Direction><RunOrder>SingleShot</RunOrder><SpeedModes FadeIn="PerStep" FadeOut="PerStep" Duration="PerStep"/>')
 for n,row in enumerate(A[a:b]):
  data=':'.join(str(fid)+':'+','.join(str(k)+','+str(v) for k,v in enumerate(d[:11 if j<4 else 4])) for j,(fid,d) in enumerate(zip([101,102,103,104,201,202,203,204],row)))
  seq.append(f'<Step Number="{n}" FadeIn="0" Hold="40" FadeOut="0" Values="60">{data}</Step>')
 seq.append('</Function>')
xml=(out/'Stage.xml').read_text().replace('@SEQUENCES@','\n'.join(seq)).replace('@TIMELINE@','\n'.join(timeline))
ET.fromstring(xml);(out/'Faded.qxw').write_text(xml)
with (out/'Cues.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Seconds','Section','Sound','Action','Basis']);w.writerows(sorted(events))
print(len(events))

