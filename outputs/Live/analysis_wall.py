"""Input only. No playback streams, disk audio or changes to Windows routing."""
import numpy as np, math,time
def sat(x):return min(1.,max(0.,float(x)))
def rounded(x):return np.round(np.asarray(x,dtype=float),3).tolist()
class Meter:
 def __init__(self,rate,N):
  self.r=rate;self.n=N;self.win=np.hanning(N);self.buffer=np.zeros((N,2))
  self.edges=np.array([20,62,165,450,2000,6000,18000]);self.bin=np.maximum(1,np.round(self.edges*N/rate).astype(int))
  self.prev=np.zeros(N//2+1);self.bands=np.zeros(6);self.t=0;self.peak=.06;self.floor=.00008
  self.flux=.018;self.short=self.long=self.trend=0;self.start=0;self.on=self.kick=self.drop=-100;self.build=0
  self.anchor=0;self.phase=0;self.phaseQ=0
 def read(self,x,t,gain,auto,bpm,quality):
  if not self.t:self.start=t
  dt=min(.25,max(.001,t-self.t));self.t=t
  n=min(self.n,len(x));self.buffer[:-n]=self.buffer[n:];self.buffer[-n:]=np.nan_to_num(x[-n:]*gain)
  stereo=self.buffer;mono=stereo.mean(1);rms=np.sqrt(np.mean(stereo**2,axis=0));lev=float(rms.max())
  self.floor+=(lev-self.floor)*min(1,dt/(.25 if lev<self.floor else 45));self.floor=min(.002,self.floor)
  quiet=lev<max(.00008,self.floor*1.6)
  self.peak=max(.009,lev,self.peak*math.exp(-dt/6));amp=0 if quiet else (.56/self.peak if auto else 2.4)
  f=np.abs(np.fft.rfft(mono*self.win))*3/self.n*amp
  raw=np.clip([np.linalg.norm(f[l:max(l+1,h)])*v for l,h,v in zip(self.bin,self.bin[1:],(1.7,1.8,2.1,2.6,4.2,6))],0,1)
  diff=np.maximum(0,f-self.prev);self.prev=f
  flux=float(np.linalg.norm(diff));base=np.linalg.norm(diff[:self.bin[2]])
  self.flux+=(flux-self.flux)*min(1,dt/.48)
  if flux>max(.048,1.75*self.flux) and t-self.on>.088:
   self.on=t
   if base>.065 and raw[:2].max()>.22 and t-self.kick>.19:
    self.kick=t
    if bpm and quality>.3:
     err=((t-self.anchor)*bpm/60+.5)%1-.5
     if self.phaseQ<.15:self.anchor=t;self.phaseQ=.19
     elif abs(err)<.18:self.anchor+=.24*err*60/bpm;self.phaseQ=min(1,self.phaseQ+.17)
     else:self.phaseQ*=.82
  self.phaseQ*=math.exp(-dt/3)
  self.bands+=(raw-self.bands)*(1-np.exp(-dt/np.where(raw>self.bands,.032,.18)))
  level=sat(lev*amp*.9+np.mean(self.bands)*.83+min(.16,self.flux*.9))
  self.short+=(level-self.short)*(1-math.exp(-dt/.43));self.long+=(level-self.long)*(1-math.exp(-dt/8))
  self.trend+=(self.short-self.trend)*(1-math.exp(-dt/2.5))
  valid=t-self.start>5 and self.long>.10
  target=sat((self.short-self.trend-.035)*5+self.bands[5]*.56) if valid else 0
  self.build+=(target-self.build)*(1-math.exp(-dt/1.1))
  if valid and self.short>self.long+.18 and self.short>.6 and t-self.kick<.12 and t-self.drop>7:self.drop=t
  drop=sat(1-(t-self.drop)/1.5)
  state='quiet' if quiet else 'drop' if drop else 'break' if valid and self.short<self.long*.62 else 'build' if self.build>.43 else 'groove'
  scope=stereo[-min(self.n,round(self.r*.025)):]
  points=np.clip(scope[np.linspace(0,len(scope)-1,128).astype(int)]*amp*.67,-1,1)
  spec=np.interp(np.geomspace(32,min(18500,self.r*.48),128)*self.n/self.r,np.arange(len(f)),np.sqrt(f)*1.6)
  return dict(t=t,bands=rounded(self.bands),wave=rounded(points[:,0]),right=rounded(points[:,1]),spec=rounded(np.clip(spec,0,1)),
   rms=rounded(rms),peak=rounded(abs(stereo).max(0)),floor=round(self.floor,6),flux=round(flux,3),kick=round(math.exp((self.kick-t)*9),3),
   onset=round(math.exp((self.on-t)*12),3),confidence=round(quality,2),phase=round(((t-self.anchor)*bpm/60)%1,3),phaseQ=round(self.phaseQ,2),
   energy=round(self.short,3),long=round(self.long,3),build=round(self.build,3),drop=round(drop,3),section=state)

