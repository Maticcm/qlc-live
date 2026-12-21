"""Offline LED review. No QLC+ connection, Art-Net, device opens, or actual playback."""
import math,sys,time,wave,subprocess
import numpy as np
from pathlib import Path
import render_wall as w
from director import Director
from mix import Mixer
from analysis_wall import Meter
from PIL import Image,ImageDraw
from unittest.mock import patch
ROOT=Path(__file__).parent
OUT=ROOT/'Review'
OUT.mkdir(exist_ok=True)
def record(R,scene):
 pop=scene in (25,26,30,32)
 song='Faded' if pop else 'Save The World'
 wav=ROOT.parent/song/(song+'.wav')
 bpm=90 if pop else 155
 B=60/bpm
 pre=8 if pop else 16
 zero=(54.793 if pop else 65.056)-pre*B
 duration=B*pre*2;W,H=1280,720
 with wave.open(str(wav)) as src:
  rate=src.getframerate();src.setpos(round(zero*rate))
  data=np.frombuffer(src.readframes(int(duration*rate)+5000),dtype='<i2').reshape(-1,2).astype('f')/32768
 meter=Meter(rate,2048)
 m=Mixer();m.send=lambda *args:None
 t0=time.perf_counter();m.last=m.frameTime=t0
 D=Director();D.last=t0-1/60
 c=m.wall.c
 c.update(auto=0,quality=100,enabled=1,hold=0,freeze=0,master=78,overall=100,delay=0,spout=0,black=0,pattern=0,live=scene,cue=scene,
  scale=100,rotation=0,camera=65,speed=100,contrast=100,follow=1,sync=78,tint=89,primary='3bcdff',secondary='7960fc',linkLoops=0,headline='DANCE',ceiling=86)
 m.s.update(follow=False,bpm=bpm);m.event(10,255,t0,m.send)
 themes=[('58caff','8062ff'),('66e8f7','5a71ee'),('a1ceff','c36afd'),('72e0fb','8751ee'),('ffa758','fd4257'),
         ('88e0ff','4866ff'),('3fe2cf','8e50ff'),('ff995d','9549ff'),('caeaff','8372ff'),('ff7b5b','623bd9')]
 colors=themes[scene-23]
 video=OUT/(str(scene)+' '+w.library[scene][0]+'.mp4')
 ff=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-ss',str(zero),'-t',str(duration),'-i',str(wav),'-vf','vflip','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(video)],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 R.custom=None
 for f in R.out:
  for tx in f.color_attachments:tx.release()
  f.depth_attachment and f.depth_attachment.release();f.release()
 R.out=[];R.material.clear()
 last=-1;maxRise=0;values=[];peak=0
 try:
  with patch('time.perf_counter',side_effect=lambda:t):
   for j in range(round(duration*60)):
    t=t0+j/60;beat=j/60/B;phase=math.floor(beat+1e-5)
    m.linkTime=t
    if phase!=last:
     if last==-1:
      m.act('look',1);m.s['bpm']=bpm
     if phase==pre//2:m.act('look',3);m.act('pulseTap')
     if phase==pre-3:m.act('shorten',1)
     if phase==pre-2:m.act('shorten',1)
     if phase==pre-1:m.act('shorten',1)
     if phase==pre:m.act('drop')
     if phase==pre+pre//2:m.act('look',9)
     for i,l in enumerate(m.s['lanes']):
      l.update(a=colors[int(i>=4)],b=colors[int(i<4)],blend=0)
     last=phase
    m.frame(t)
    lo=int(j*rate/60);hi=int((j+1)*rate/60)
    m.wall.audio=meter.read(data[lo:hi],t,1,1,bpm,.9)
    p=m.wall.packet(m,t)
    if scene==31:p['countdown']=max(0,pre-phase) if phase>=pre-8 else 0
    p['take']=1
    D.queue.append(p);D.frame(t)
    R.render(D,c,(W,H),False)
    if not j%2:
     raw=R.out[2].read(components=3,alignment=1);ff.stdin.write(raw)
     v=np.frombuffer(raw,'u1').reshape(-1,3)[::67].mean()/255
     if values:maxRise=max(maxRise,v-values[-1])
     values.append(v);peak=max(peak,v)
 finally:ff.stdin.close()
 if ff.wait():raise RuntimeError('ffmpeg')
 print(scene,song,round(zero,3),'cue',round(pre*B,3),round(peak,3),round(maxRise,3),R.ctx.error,flush=True)
def sheets(ids):
 frames=[];sums=[]
 for i in ids:
  fn=next(OUT.glob(str(i)+' *.mp4'))
  raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(fn),'-vf','scale=224:126','-pix_fmt','rgb24','-f','rawvideo','-'],creationflags=subprocess.CREATE_NO_WINDOW)
  m=np.frombuffer(raw,'u1').reshape(-1,126,224,3)
  diffs=np.abs(np.diff(m.astype('int16'),axis=0)).mean((1,2,3))
  sums.append([i,len(m),round(float(np.mean(diffs)),2),round(float(np.max(diffs)),2),int(np.argmax(diffs))])
  ticks=[.13,.37,.48,.515,.59,.72,.92]
  frames.append(np.concatenate([m[int(len(m)*q)] for q in ticks],axis=1))
 Image.fromarray(np.concatenate(frames)).save(OUT/'Motion.jpg',quality=94)
 (OUT/'Intervals.csv').write_text('Scene,Frames,Mean pixel difference,Max difference,Frame\n'+'\n'.join(','.join(map(str,row)) for row in sums))
if __name__=='__main__':
 ids=list(range(23,33))
 if '--sheets' not in sys.argv:
  g=w.g;assert g.init();g.window_hint(g.VISIBLE,0);g.window_hint(g.CONTEXT_VERSION_MAJOR,3);g.window_hint(g.CONTEXT_VERSION_MINOR,3)
  win=g.create_window(1280,720,'',None,None);g.make_context_current(win);g.swap_interval(0)
  w.cache=OUT;R=w.Renderer(True)
  for scene in [int(n) for n in sys.argv[1:]] or ids:record(R,scene)
  g.terminate()
 sheets(ids)
