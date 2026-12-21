"""Compile the backed-up native QLC+ show. No live playback or hardware I/O.
Run python refine.py [path-to-original.mp3]. Requires numpy, scipy, soundfile.
The matching decoded WAV must remain in the parent folder."""
from pathlib import Path
import numpy as np, soundfile as sf, sys,csv,re,xml.etree.ElementTree as ET
from scipy.signal import correlate,find_peaks
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
src=Path(__file__).resolve().parent
out=src.parent
audio=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads/Save The World.mp3'
y,sr=sf.read(audio,dtype='float32')
wav,s=sf.read(out/'Save The World.wav',dtype='float32')
assert sr==s==44100 and len(y)==len(wav)==8605696 and np.corrcoef(y[::17,0],wav[::17,0])[0,1]>.999
y=y.mean(1);del wav
# Confirm the repeated kick against the full waveform before using the fitted grid.
def fit(x,n):
 k=round(x*sr);ref=y[k:k+5000];a=[]
 for j in range(n):
  i=round((x+j*60/155)*sr)
  a.append((i-2205+correlate(y[i-2205:i+7205],ref,mode='valid').argmax())/sr)
 return np.polyfit(np.arange(n),a,1)
fits=[fit(65.06,56),fit(164.15,64)]
assert all(abs(60/g[0]-155)<.01 for g in fits)
B=60/155
# 5 ms spectral edge tracker plus longer piano partial estimate.
def transient(x,lo=250,hi=8000,radius=.045):
 tt=x+np.arange(-radius,radius+.001,.005)
 a=np.array([y[round(z*sr)-1024:round(z*sr)+1024] for z in tt])
 m=np.abs(np.fft.rfft(a*np.hanning(2048)))[:,int(lo*2048/sr):int(hi*2048/sr)]
 flux=np.linalg.norm(np.maximum(0,np.diff(m,axis=0)),axis=1)
 return tt[1+flux.argmax()]
def partial(x):
 z=y[round((x+.035)*sr):round((x+.175)*sr)]
 a=abs(np.fft.rfft(z*np.hanning(len(z)),44100))
 return int(np.argmax(a[190:1100])+190)
xml=(src/'Base.qxw').read_text()
root=ET.fromstring(xml)
steps=root.findall('.//{*}Step')
assert len(steps)==4879 and all(r.get('Hold')=='40' for r in steps)
T=np.arange(len(steps))*.04;N=len(T)
A=np.zeros((N,8,11))
for r,st in enumerate(steps):
 a=st.text.split(':')
 for j in range(8):
  q=np.array(a[2*j+1].split(','),int);A[r,j,q[::2]]=q[1::2]
assert np.all(A[:,:4,8]==48) and not A[:,:4,7].any()
H=A[:,:4,9];P=A[:,4:,0];RGB=A[:,:4,4:7];wash=A[:,4:,1:4]
origH=H.copy();origP=P.copy()
starts=[float(n.get('StartTime'))/1000 for n in root.findall('.//{*}ShowFunction') if n.get('ID')!='60']
names=[n.get('Name')[5:].strip() for n in root.findall('.//{*}Function[@Type="Sequence"]')]
events=[]
def note(t,what,rank,conf,action):
 j=max(0,np.searchsorted(starts,t+.012,side='right')-1)
 events.append([round(t,4),names[j],1+int(max(0,t-starts[j])/(8*B)),what,rank,conf,action])
def ramp(t,x,y):
 z=np.clip((t-x)/(y-x),0,1);return z*z*(3-2*z)
def pulse(dest,j,x,amp,decay=.28,attack=.06):
 u=T-x
 dest[:,j]+=amp*ramp(T,x-attack,x)*np.exp(-np.maximum(u,0)/decay)
# Retain the source vocal line, echo and piano dimmer tracks. Simplify the answers.
order=[0,2,3,1]; side=np.array([-1,1,-1,1])
P[:]=gaussian_filter1d(P,1.3,axis=0)*.81
H[:]=gaussian_filter1d(H,.9,axis=0)*.95
ticks=list(csv.DictReader((src/'Source cues.csv').open(encoding='utf-8-sig')))
for row in ticks:
 x=float(row['Seconds']);g=row['Gesture'];f=row['Fixture']
 if g in ('Vocal line','Vocal stress','Piano','Piano coda','Pickup knock') and f!='Movement':
  if g=='Piano':
   j=int(f[-1])-1
   note(x,'Piano, strongest partial near %d Hz'%partial(x),'primary','high',f+' inherits the note, warm core over blue')
   pulse(H,j,x,40,.35)
  elif g=='Vocal line':
   note(x,'Sung line','primary','high',f+' carries phrase, the far PAR answers')
   pulse(P,2+(int(f[-1])%2),x+.32,54,.43)
  else:note(x,g,'secondary' if g=='Vocal stress' else 'primary','medium',f+' sustained response')
 if g=='Lead attack':
  tt=transient(x,320,3500);j=int(f[-1])-1
  note(tt,'Upper melodic attack, vocal or synth','secondary','medium',f+' soft note, moving row continues')
  pulse(P,j,tt,27,.21)
 if g=='Snare roll':
  note(x,'Percussion roll edge','support','medium','Accumulate tension in wash, no individual flash')
 if g=='Hat / offbeat':
  note(x,'High percussion / offbeat','support','medium','Pass to '+f+' at low contrast')
 if g=='Bass push':
  note(x,'Low-frequency crest','support','medium','Leave space for lead, retain deep bed')
# x positions in metres, audience left to right order 101,103,104,102.
X=np.array([-2.52,2.52,-.64,.64]); height=3.17
# All destinations are defined by the beam centre at a plane 14 m from truss.
D=14.
forms={'line':X,'close':np.array([-.91,.91,-.30,.30]),'wide':np.array([-8,8,-2.5,2.5]),
 'fan':np.array([-5.8,5.8,-1.7,1.7]),'cross':np.array([2.35,-2.35,1.0,-1.0]),
 'gate':np.array([-6,6,.94,-.94]),'bow':np.array([.78,-.78,-4,4])}
marks={}
def pose(x,name):
 marks[x]=np.degrees(np.arctan2(forms[name]-X,D))
 note(x,'Formation','structure','design',name+' at reference plane')
for x,name in [(0,'close'),(10.9,'line'),(18.8,'close'),(23.6,'line'),(24.8,'fan'),(30.99,'line'),(37.19,'close'),(43.38,'fan'),(49.57,'line'),(55.76,'close'),(60.32,'close'),(63.6,'line'),(64.16,'line'),(65.056,'fan'),(87.16,'close'),(89.98,'line'),(101.45,'line'),(110.6,'close'),(113.55,'close'),(114.6,'gate'),(120.8,'line'),(127,'cross'),(133.18,'fan'),(138.65,'close'),(139.86,'line'),(148.7,'line'),(151.76,'fan'),(158,'close'),(161.04,'close'),(163.05,'close'),(163.46,'line'),(164.153,'wide'),(188.93,'line'),(192.03,'close'),(195.14,'close')]:pose(x,name)
def beat(k):return .024+k*B
for k,name in [(176,'fan'),(184,'line'),(191,'line'),(193,'close'),(195,'fan'),(197,'close'),(199,'fan'),(200,'line'),(208,'line'),(216,'gate'),(222,'line'),(432,'wide'),(440,'gate'),(445,'gate'),(448,'cross'),(452,'wide'),(455,'line'),(456,'line'),(472,'line'),(476,'wide'),(480,'close'),(484,'wide'),(487,'wide')]:pose(beat(k),name)
# Fan blades land on alternating kicks. Keep one plane during each scissor phrase.
for k,openform,shut in [(168,'fan','line'),(424,'wide','fan'),(184,'line','close'),(432,'wide','fan')]:
 for j in range(1,8):pose(beat(k+j),shut if j%2 else openform)
ks=sorted(marks)
yaw=PchipInterpolator(ks,[marks[k] for k in ks])(T)
# Straight strokes over the room. Keep the lower edge of the nominal 17 degree cone above horizontal.
keys={}
def stroke(x,e):keys[x]=np.broadcast_to(e,(4,)).copy()
for b in (0,89.806):
 for j,u in enumerate([0,.56,2.14,3.8,5.25,6.78,8.11,9.72,10.64,11.64,12.6,13.2,14.17,14.93,15.72,16.3,17.3,17.86,18.79,19.59,20.34,20.8,21.51,23.36]):
  stroke(b+u,10.5+(j%2)*(7 if u<11 else 11))
for k0 in (64,296):
 for j in range(64):
  stroke(beat(k0+j),11+(j%2)*(10 if j<32 else 13))
 for j in range(4):
  x=beat(k0+16*j)
  note(x,'Hook phrase '+str(j+1),'primary','high','Open the vocal line, rotate pair leadership')
  for l in range(2):
   z=(T>=x)&(T<x+16*B)
   H[z,2*l:2*l+2]*=1.05 if (j+l)%2==0 else .58
for k,n in [(128,23),(392,16)]:
 for j in range(8):stroke(beat(k+j),11+(j%2)*13)
 for j in range(n+16):stroke(beat(k+8+.5*j),12+(j%2)*4.7)
 a=beat(k);b=60.16 if k==128 else 161.06
 z=(T>=a)&(T<b);u=(T[z]-a)/(b-a)
 H[z]=np.stack([100+60*u,100+60*u,60+102*u,60+102*u],axis=1)
 H[z,:2]*=(1-.84*ramp(u,.60,.99))[:,None]
 P[z]=60+.38*P[z]+28*u[:,None]
 note(a,'Chant and roll','primary','high','Compress from the wings into the inner pair')
 note(beat(k+8),'Roll subdivision','secondary','high','Halve sweep period and cut travel to 4.7 degrees')
for j,x in enumerate([60.56,61.91,62.68,63.46,64.23,64.66,87.16,88.39,139.76,140.746,142.296,143.266,145.386,146.936,148.486,150.02,151.26,161.5,162.28,163.06,163.55,189.48,190.476,192.026,194.86,195.16]):
 stroke(x,11+8*(j%2))
for k,n in [(168,56),(424,64)]:
 final=k==424
 for j in range(n):
  amp=10 if j<16 else 8
  if 24<=j<32:amp=4
  if final and j>=48:amp=12
  if j<8 or (final and j<16) or (not final and 16<=j<23):
   stroke(beat(k+j),12)
  elif j in (12,13,14,15,20,21,22,23,36,37,38,39,44,45,46,47,56,57,58,59):
   stroke(beat(k+j),12)
   stroke(beat(k+j+.5),16.7)
   note(beat(k+j+.5),'Kick answer','secondary','design','Short return between downbeats')
  else:stroke(beat(k+j),10.5+min(13,amp+3)*((j+int(not final))%2))
  note(beat(k+j),'Kick','primary' if j%8==0 else 'secondary','high','Stroke or formation arrival, '+('unfold' if final else 'pair dialogue'))
 a=beat(k);z=(T>=a-.128)&(T<beat(k+n));b=(T[z]-a)/B
 # Transfer brightness continuously across pairs. No on/off chase.
 phase=np.cos(np.pi*b/2)
 if final:
  phase=np.cos(np.pi*b/4)
  left=.5+.5*np.sin(np.pi*b/4)
  gain=1-.46*ramp(b,53,56)+.4*ramp(b,59,61)
  H[z]=np.c_[137+44*phase,137+44*phase,116-39*phase,116-39*phase]*gain[:,None]
  H[z]+=np.outer(np.sin(np.pi*b/4)*24,[1,-1,1,-1])
 else:
  H[z]=np.c_[102+50*phase,102+50*phase,110-50*phase,110-50*phase]
  H[z,0:2]*=(1-.72*(ramp(b,15,16)-ramp(b,21,23)))[:,None]
 P[z]=.31*P[z]+(88 if final else 77)
 # Answer the high percussion with a small ripple. Keep the entire field stable.
 for row in ticks:
  x=float(row['Seconds'])
  if a<=x<beat(k+n) and row['Gesture']=='Hat / offbeat':
   pulse(P,int(row['Fixture'][-1])-1,x,24,.135,.06)
 for j in range(0,n,8):
  x=beat(k+j)
  if j%16==0:
   for f in (range(4) if j==0 else [0,1]):pulse(H,f,x,46,.46,.115)
  note(x,'Phrase return','primary','high','Wider shoulders and diagonal answer' if final else 'Centre line answered by outer frame')
 for j in range(1,n,2):
  x=transient(beat(k+j),1200,8500,.031)
  note(x,'Backbeat / clap candidate','support','medium','Soft paired PAR answer')
  pulse(P,2+(j//2)%2,x,24,.23,.09)
# Endpoints are extrema. Phase offsets ramp in and release at phrase boundaries.
ks=sorted(keys);elev=np.zeros((N,4))
for a,b in zip(ks,ks[1:]):
 z=(T>=a)&(T<b)
 elev[z]=keys[a]+(.5-.5*np.cos(np.pi*(T[z]-a)/(b-a)))[:,None]*(keys[b]-keys[a])
for first in (80,128,200,312,392,456):
 x=beat(first);yend=beat(first+16);rev=first>=296
 w=ramp(T,x,x+4*B)-ramp(T,yend-4*B,yend)
 for j,f in enumerate(order[::-1] if rev else order):
  elev[:,f]=np.interp(T-(j-1)*B*.5*w,T,elev[:,f])
 note(x,'Wave','secondary','high','Right to left' if rev else 'Left to right')
# Split the rig by axis. Use the side pair to draw a bold lateral meter.
# At full tilt cadence, leave the inner pair to conduct eighths independently.
def blades(k,n,ids,first,last,level,reverse=False):
 a=beat(k);b=beat(k+n);ix=(T>=a)&(T<=b);q=(T[ix]-a)/B
 mix=.5-.5*np.cos(q*np.pi)
 if reverse:mix=1-mix
 v=first+(last-first)*mix
 edge=ramp(T[ix],a,a+B*1.9)-ramp(T[ix],b-B*1.9,b)
 for j in ids:
  yaw[ix,j]+=edge*(side[j]*v-yaw[ix,j])
  elev[ix,j]+=edge*(level-elev[ix,j])
 note(a,'Scissors','primary','design','Mirrored lateral strokes on beats for '+str(n)+' counts on '+str([101+j for j in ids]))
for k,n in [(128,27),(392,24)]:
 blades(k,n,[0,1],-6,9,13)
for k,n in [(168,8),(184,8),(424,16)]:
 blades(k,n,[2,3],-9,6,12,True)
for k,n in [(184,8),(432,8)]:
 blades(k,n,[0,1],0,15,12)
for k in (176,200,440,456,472):
 blades(k,8,[0,1],-4,9,14)
# Preserve floor color identities. Lower white contribution for readable color in haze.
RGB[:]=.82*RGB+.18*wash
for start,end,c1,c2 in [(65.04,86.72,[42,170,255],[149,223,255]),(164.15,188.82,[255,88,26],[255,180,79])]:
 w=(ramp(T,start-.20,start)-ramp(T,end-.32,end))[:,None,None]
 RGB[:]=RGB*(1-.76*w)+.76*w*np.array([c1,c1,c2,c2])
# Black transitions and move-in-black windows. Keep the visible screen independent.
for a,b in [(22.18,23.93),(60.16,60.47),(64.82,65.056),(77.21,77.44),(86.72,87.05),(88.68,90.34),(111.986,113.736),(139.39,139.92),(161.06,161.37),(163.04,163.48),(164.02,164.153),(176.30,176.53),(186.78,187),(188.82,188.95)]:
 for d in [H,P]:
  d*= (1-ramp(T,a-.25,a)+(ramp(T,b-.097,b-.008) if b in (65.056,164.153) else ramp(T,b-.02,b+.115)))[:,None]
 note(a,'Phrase rest / edit','structure','high','Fade out, reopen at %.3f'%b)
# Hide changes of axis and reserve the last fan for the final hook.
for a,b in [(23.1,24.6),(64.18,64.76),(163.05,163.86),(188.62,189.12)]:
 H[:]*=(1-ramp(T,a-.19,a)+ramp(T,b,b+.17))[:,None]
# Suppress one-frame jumps at section seams and allow for finite motor acceleration.
H[:]=gaussian_filter1d(H,1,axis=0);P[:]=gaussian_filter1d(P,1.1,axis=0)
for d in [H,P]:d*= (1-ramp(T,193.5,194.55))[:,None]
H[:]*=1+.14*ramp(elev,12,22)
for d in [yaw,elev]:d[:]=gaussian_filter1d(d,1.52,axis=0,mode='nearest')
for d,limit in [(yaw,90),(elev,55)]:
 speed=abs(np.diff(d,axis=0)).max()*25
 acceleration=abs(np.diff(d,n=2,axis=0)).max()*625
 print('Peak speed and acceleration',speed,acceleration)
 assert speed<limit and acceleration<500, 'Check the rehearsal motion limits'
assert elev.min()>9 and np.all(A[:,:4,10]==0)
for j,d in [(0,65536*(1/3+yaw/540)),(2,65536*(.5-(90+elev)/265))]:
 words=np.rint(d).astype(int);assert words.min()>0 and words.max()<65536
 A[:,:4,j]=words//256;A[:,:4,j+1]=words%256
def compile_step(m):
 r=next(rows)
 return m[1]+':'.join(str(fid)+':'+','.join(str(k)+','+str(v) for k,v in enumerate(d[:11 if i<4 else 4])) for i,(fid,d) in enumerate(zip([101,102,103,104,201,202,203,204],r)))+'</Step>'
rows=iter(np.clip(A.round(),0,255).astype(int))
xml=re.sub(r'(<Step [^>]+>)([^<]+)</Step>',compile_step,xml)
xml=xml.replace('Name="SAVE THE WORLD RGB"','Name="SAVE THE WORLD RGB / KINETIC"').replace('WINSON   /   SAVE THE WORLD   RGB','WINSON   /   SAVE THE WORLD   LIVE')
ET.fromstring(xml)
(out/'Save The World RGB.qxw').write_text(xml)
(out/'Save The World.qxw').write_text(xml)
with (out/'Musical events.csv').open('w',newline='') as fp:
 w=csv.writer(fp);w.writerow(['Seconds','Section','Eight-beat phrase','Sound or cue','Importance','Confidence','Interpretation']);w.writerows(sorted(events))
print('events',len(events),'min elevation',elev.min())





