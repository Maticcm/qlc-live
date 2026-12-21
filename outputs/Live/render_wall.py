"""Supervised OpenGL output. No Art-Net, MIDI, device access or show commands."""
import sys,time,os,json,socket,math,traceback,threading,queue,ctypes,mmap,secrets
from pathlib import Path
from wall import cache,P,library,clamp,log
sys.path.insert(0,str(P/'wall_lib'))
import glfw as g,moderngl as gl
import numpy as np
from PIL import Image,ImageDraw
from director import Director
from hero import Hero
VERT="""#version 330
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
COPY="""#version 330
in vec2 uv;layout(location=0) out vec4 frag;layout(location=1) out vec4 clean;uniform sampler2D pic;
void main(){frag=texture(pic,uv);clean=frag;}
"""
DOT="""#version 330
in float weight;in float tone;out vec4 frag;
void main(){
 vec2 d=gl_PointCoord-.5;float v=exp(-dot(d,d)*15.)*weight;
 frag=vec4(v,v*tone,0.,1.);
}"""
def setu(p,**data):
 for k,v in data.items():
  if k in p:p[k].value=v
def displays():
 res=[]
 for m in g.get_monitors():
  x,y=g.get_monitor_pos(m);w,h=g.get_video_mode(m).size;res.append([x,y,w,h])
 return res
class Monitor:
 def __init__(self):
  self.gpu=None
  try:
   self.api=ctypes.WinDLL('nvml.dll')
   if self.api.nvmlInit_v2()!=0:return
   dev=ctypes.c_void_p()
   if self.api.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(dev))==0:self.gpu=dev
  except Exception:pass
 def read(self):
  if self.gpu:
   stat=(ctypes.c_uint*2)()
   if self.api.nvmlDeviceGetUtilizationRates(self.gpu,stat)==0:return int(stat[0])
  return -1
class VideoPair:
 # Publish only after both readbacks complete. A slow desk skips straight to the latest slot.
 size=480*270*4
 def __init__(self):
  self.name=secrets.token_hex(16)
  self.data=mmap.mmap(-1,64+6*self.size,tagname='Local\\QLCWall_'+self.name)
  self.number=ctypes.c_uint32.from_buffer(self.data)
 def send(self,program,cue):
  seq=(self.number.value+1)&0xffffffff or 1
  offset=64+2*(seq%3)*self.size
  program.read_into(self.data,components=4,write_offset=offset)
  cue.read_into(self.data,components=4,write_offset=offset+self.size)
  self.number.value=seq

class Preview:
 def __init__(self):
  self.q=queue.Queue(40)
  threading.Thread(target=self.worker,daemon=True).start()
 def write(self,name,target):
  if not self.q.full():self.q.put_nowait((name,target.size,target.read(components=3,alignment=1)))
 def worker(self):
  while True:
   name,size,pixels=self.q.get()
   try:
    tmp=cache/(name+'.tmp')
    Image.frombytes('RGB',size,pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(tmp,'JPEG',quality=90,subsampling=0)
    tmp.replace(cache/(name+'.jpg'))
   except OSError:pass
   finally:self.q.task_done()
class Renderer:
 def __init__(self,sim):
  self.sim=sim;self.ctx=ctx=gl.create_context(require=330)
  print(time.ctime(),ctx.info['GL_RENDERER'],ctx.info['GL_VERSION'])
  self.sender=None;self.shared=False;self.failed=False
  self.gpu=Monitor();self.preview=Preview();self.video=VideoPair();self.out=[];self.shaders=[]
  src=(P/'visual.glsl').read_text()
  for vert,frag in [(VERT,'#version 330\n#define FRAG\n'+src),('#version 330\n#define POINTS\n'+src,DOT),
                    (VERT,(P/'compose.glsl').read_text()),(VERT,COPY)]:
   program=ctx.program(vertex_shader=vert,fragment_shader=frag)
   self.shaders.append((program,ctx.vertex_array(program,[])))
  ctx.enable(gl.PROGRAM_POINT_SIZE);ctx.blend_func=gl.ONE,gl.ONE
  self.data=ctx.texture((128,1),3,dtype='f4');self.groups=ctx.texture((16,1),4,dtype='f4')
  for tx in [self.data,self.groups]:tx.repeat_x=tx.repeat_y=False
  self.hero=Hero(ctx,VERT);self.material={}
  self.tile=self.target((320,180));self.cue=self.target((480,270));self.pre=self.target((480,270),True);self.sample=self.target((480,270))
  self.noise=np.zeros((128,3),'f');self.custom=None;self.q=100
  self.lastTake=None;self.blending=False;self.interrupted=False
  self.budget=0.;self.samples=0;self.queries=[];self.lastAdjust=-15
 def target(self,size,depth=False,history=False):
  # Program and unflashed history share a single draw. Preview needs only one attachment.
  textures=[self.ctx.texture(size,4) for _ in range(2 if history else 1)]
  for tx in textures:tx.repeat_x=tx.repeat_y=False
  f=self.ctx.framebuffer(textures,self.ctx.depth_renderbuffer(size) if depth else None);f.clear(0,0,0,1);return f
 def resize(self,size):
  if self.custom==size:return
  temp=[self.target(size,i<2,history=i>=2) for i in range(4)]
  if self.out:
   self.copy(self.out[2],temp[2],-1)
   if self.interrupted:self.copy(self.out[0],temp[0])
  for f in self.out:
   self.material.pop(f.glo,None)
   if f.depth_attachment:f.depth_attachment.release()
   for tx in f.color_attachments:tx.release()
   f.release()
  self.out=temp;self.custom=size
 def copy(self,src,dst,attachment=0):
  dst.use();src.color_attachments[attachment].use(0);self.shaders[3][1].render(vertices=3)
 def update(self,D,c):
  a=D.audio
  if 'wave' in a:
   self.noise+=(np.array([a['wave'],a['right'],a['spec']],dtype='f').T-self.noise)*min(1,D.dt*25)
  else:self.noise*=.86
  self.data.write(self.noise.tobytes());self.groups.write(np.asarray(D.groups,dtype='f').tobytes())
  self.hero.update(D,c,self.aspect)
  self.par=dict(time=D.t,detail=D.detail,energy=D.energy,beat=D.kick,bass=D.bass,top=D.hi,drive=D.drive,
   aspect=self.aspect,scale=c['scale']*.01*D.ratio,angle=c['rotation']*math.pi/180+D.spin,offset=D.offset,audioData=4)
 def draw(self,i,target):
  target.use();target.clear();self.data.use(4)
  self.material[target.glo]=i>=23
  if i>=23:return self.hero.draw(i,target)
  pts=i in (6,7,8,9,10,11,20,22);p,v=self.shaders[int(pts)]
  setu(p,scene=i,pix=2./target.size[1],**self.par)
  if pts:
   self.ctx.enable(gl.BLEND)
   v.render(mode=gl.POINTS,vertices=4096 if i==20 else 19440 if i in (7,11) else int((5200 if i in (8,9,10) else 9600)*(1.+self.par['detail'])))
   self.ctx.disable(gl.BLEND)
  else:v.render(vertices=3)
 def compose(self,D,c,before,after,prev,dest,raw=False):
  dest.use()
  for n,f in enumerate((before,after,prev)):f.color_attachments[-1 if n==2 else 0].use(n)
  self.groups.use(3);p,v=self.shaders[2]
  cap=min(.87,c['ceiling']*.01)
  level=1. if raw else c['overall']*.01*min(cap,c['master']*.01*D.gain)
  safe=c['safe']*.005
  setu(p,interrupted=self.interrupted and not raw,ceiling=1. if raw else cap*c['overall']*.01,heroA=self.material.get(before.glo,False),heroB=self.material.get(after.glo,False),gate=D.gate,gateColor=D.gateColor,beforeTex=0,nowTex=1,historyTex=2,groups=3,phase=1. if raw else D.phase,contrast=c['contrast']*.01,intensity=level,
   spatial=D.spatial,chase=D.chase,scatter=D.env['scatter']*c['sync']*.01,dt=D.dt,groupGain=c['sync']*.005,
   transition=D.transition,pattern=0 if raw else c['pattern'],safe=(safe,safe),zoom=tuple((1-c[k]*.02)*100/c['fit'] for k in ('cropX','cropY')),
   flip=(1.-2*c['flipX'],1.-2*c['flipY']),first=D.pal[0],second=D.pal[1],turn=c['turn']*math.pi*.5,
   size=tuple(map(float,dest.size)),blackout=D.black and not raw,freeze=D.frozen,raw=raw)
  v.render(vertices=3)
 def thumb(self,D,c,i):
  self.draw(i,self.pre);self.compose(D,c,self.pre,self.pre,self.pre,self.tile,True);self.preview.write(str(i),self.tile)
 def share(self,tex,on):
  if not on:
   if self.sender:self.sender.releaseSender()
   self.sender=None;self.shared=False;self.failed=False
  elif not self.failed:
   try:
    if self.sender is None:
     from SpoutGL import SpoutSender
     self.sender=SpoutSender()
     self.sender.setSenderName('QLC Visuals Test' if self.sim else 'QLC Visuals')
    self.shared=self.sender.sendTexture(tex.glo,3553,tex.width,tex.height,True,0)
   except Exception as e:
    self.failed=True;self.shared=False;log('spout',e)
 def render(self,D,c,size,monitor):
  self.aspect=size[0]/size[1] if c['turn']%2==0 else size[1]/size[0]
  ratio=min(self.q,c['quality'])*.01
  if c['pattern']:ratio=1.
  if not D.frozen or not self.custom:self.resize(tuple(max(1,round(n*ratio)) for n in size))
  a,b,old,new=self.out
  self.update(D,c)
  if not D.black and not D.frozen:
   if self.lastTake!=D.seq:
    # On a re-take start at the clean displayed composite, not the skipped destination.
    self.interrupted=self.blending and D.phase<1
    if self.interrupted:self.copy(old,a,-1)
    self.lastTake=D.seq
   self.blending=D.phase<1
   if not self.blending:self.interrupted=False
   elif not self.interrupted:self.draw(D.previous,a)
   self.draw(D.current,b)
  elif D.black:
   self.blending=self.interrupted=False
  self.compose(D,c,a,b,old,new)
  if monitor:
   self.draw(c['cue'],self.pre)
   self.compose(D,c,self.pre,self.pre,self.pre,self.cue,True)
   self.copy(new,self.sample)
   self.video.send(self.sample,self.cue)
  self.copy(new,self.ctx.screen)
  self.share(new.color_attachments[0],c['spout'])
  if not D.frozen:self.out=[a,b,new,old]
 def warm(self,D,c):
  self.aspect=16/9;self.update(D,c)
  self.par.update(time=3.7,beat=.24,bass=.33)
  self.hero.params.update(t=5.1,travel=1.,release=.54,build=.13,hit=.32)
  for i in list(range(23,len(library)))+list(range(23)):self.thumb(D,c,i)
  self.ctx.finish()
def share_test(R):
 if '--receive' in sys.argv:
  from SpoutGL import SpoutReceiver
  rx=SpoutReceiver();rx.setReceiverName('QLC Visuals Test')
  dest=R.ctx.texture((320,180),4)
  try:
   for _ in range(60):
    rx.receiveTexture(dest.glo,3553,False,0)
    if rx.isUpdated():continue
    if rx.isConnected() and max(dest.read()[:3])>0:break
    time.sleep(.025)
   print('Spout local test',rx.isConnected(),rx.getSenderWidth(),rx.getSenderHeight(),list(dest.read()[:4]))
  finally:rx.releaseReceiver()
  return
 import subprocess
 tex=R.target((320,180));tex.clear(.25,.125,.32,1.)
 R.ctx.screen.use();R.share(tex.color_attachments[0],True)
 worker=subprocess.Popen([sys.executable,'-B',__file__,'--test','--share','--receive'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 try:
  for i in range(240):
   if worker.poll() is not None:break
   R.share(tex.color_attachments[0],True);time.sleep(.025)
 finally:
  R.share(None,False)
  if worker.poll() is None:worker.kill()
  print(worker.communicate()[0].decode("utf8","replace"))
def demo(D):
 from mix import Mixer
 m=Mixer();t=time.perf_counter();m.frame(t);d=m.wall.packet(m,t)
 D.queue.append(d);D.frame(t);D.t=3.7
 return m,d['c']
def test(R,D):
 m,c=demo(D);R.warm(D,c);R.preview.q.join()
 sheet=Image.new('RGB',(320*4,206*math.ceil(len(library)/4)));draw=ImageDraw.Draw(sheet)
 for i,l in enumerate(library):
  tile=Image.open(cache/(str(i)+'.jpg'));x=i%4*320;y=i//4*206
  sheet.paste(tile,(x,y));draw.text((x+10,y+182),l[0])
 sheet.save(cache/'library.jpg',quality=93)
 t=time.perf_counter();D.since=0
 for i in range(7200):
  now=t+i/60;d=m.wall.packet(m,now);d.update(clock=i/30,live=True,light=[[128,40,182,255]]*8)
  c.update(transition=(i//180)%10,live=(i//180)%len(library),black=int(1450<i<1460))
  d.update(pulse=255,crest=math.exp(-(i%30)/7),gate=2400<i<2600,gatePhase=(i/30)%1)
  d['take']=int(i//180);d['c']=dict(c);D.queue.append(d);D.frame(now)
  R.render(D,c,(1920,1080),i%10==0)
  if c['black']:assert max(R.out[2].read(components=3))==0
  if i%90==0:R.ctx.finish()
 R.ctx.finish();print('7200 simulated frames',time.perf_counter()-t,R.ctx.error)
 # Restart a dissolve twelve frames in. The new transition must begin at the
 # displayed clean composite, even if the skipped scene is much brighter.
 c.update(transition=0,duration=1600,overall=100,master=100,ceiling=85,black=0,echo=0,mode=0,pattern=0)
 D=Director()
 for i in range(90):
  now=t+122+i/60;d=m.wall.packet(m,now)
  dest=25 if i<60 else 27 if i<72 else 29
  d['c']=dict(c,live=dest,ceiling=10 if i>=85 else 85)
  d['take']=dest;D.queue.append(d);D.frame(now)
  R.render(D,d['c'],(640,360),False)
  if i==71:before=R.out[2].read(components=3)
  if i==72:assert before==R.out[2].read(components=3)
  if i==85:assert max(R.out[2].read(components=3))<=26
 assert max(before)>26 and R.ctx.error=='GL_NO_ERROR'
 print('Interrupted wall transition and immediate ceiling passed')
def main():
 global cache
 sim='--test' in sys.argv
 if sim:cache=cache/'Simulation'
 if not g.init():raise RuntimeError('No display')
 g.window_hint(g.VISIBLE,0);g.window_hint(g.CONTEXT_VERSION_MAJOR,3);g.window_hint(g.CONTEXT_VERSION_MINOR,3);g.window_hint(g.OPENGL_PROFILE,g.OPENGL_CORE_PROFILE)
 g.window_hint(g.SAMPLES,0);g.window_hint(g.AUTO_ICONIFY,0)
 w=g.create_window(960,540,'Visuals   /   LED wall preview',None,None)
 if not w:raise RuntimeError('OpenGL unavailable')
 g.make_context_current(w);g.swap_interval(0);g.set_input_mode(w,g.CURSOR,g.CURSOR_HIDDEN)
 cache.mkdir(parents=True,exist_ok=True);D=Director();R=Renderer(sim)
 if sim:
  if '--share' in sys.argv:share_test(R)
  else:test(R,D)
  g.terminate();return
 sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.connect(('127.0.0.1',int(sys.argv[1])));sock.setblocking(False)
 def send(**data):
  try:sock.send(sys.argv[2].encode()+json.dumps(data).encode())
  except OSError:pass
 send(hello=1)
 start=last=rate=summary=time.perf_counter();frames=slow=0;fps=0;gpu=-1;position=None;screenList=displays()
 deadline=0.;ready=False;seq=-1;clock=0;escape=False;frameMs=0;shown=False;bad=False
 try:
  while not g.window_should_close(w):
   g.poll_events();now=time.perf_counter()
   for _ in range(32):
    try:d=json.loads(sock.recv(62000))
    except (BlockingIOError,ConnectionResetError):break
    if not D.queue or d['t']>D.queue[-1]['t']:D.queue.append(d)
   if not D.queue:
    if now-start>6:raise TimeoutError('No desk packets')
    send(hello=1);time.sleep(.025);continue
   d=D.queue[-1];c=d['c']
   if now-d['t']>3:return
   D.frame(now)
   if not ready:
    R.warm(D,c);R.preview.q.join();ready=True;continue
   if now-summary>.24:
    summary=now
    screens=displays()
    if screens!=screenList:
     screenList=screens;escape=True;bad=True
   if g.get_key(w,g.KEY_ESCAPE)==g.PRESS and c['mode']:escape=True
   if escape:
    send(window=True)
    if not c['mode']:escape=False;bad=False
   mode=0 if escape else c['mode']
   if mode and c['display']>=len(screenList):escape=True;bad=True;continue
   loc=(mode,c['display'],c['width'],c['height'],c['left'],c['top']) if mode else (0,)
   if loc!=position:
    if mode==1:x,y,width,height=screenList[c['display']]
    elif mode==2:x,y,width,height=c['left'],c['top'],c['width'],c['height']
    else:x,y,width,height=2780,675,900,506
    if not mode and len(screenList)<2:x,y=60,130
    elif not mode:
     ox,oy,sw,sh=screenList[1];width=min(900,int(sw*.49));height=round(width*9/16);x=ox+sw-width-22;y=oy+sh-height-66
    g.set_window_attrib(w,g.DECORATED,int(mode==0));g.set_window_attrib(w,g.FLOATING,int(mode!=0))
    g.set_window_pos(w,x,y);g.set_window_size(w,width,height);position=loc
    if mode:g.set_input_mode(w,g.CURSOR,g.CURSOR_HIDDEN)
   size=g.get_framebuffer_size(w)
   if min(size)<1:size=lastSize if 'lastSize' in locals() else (960,540)
   lastSize=size
   R.ctx.screen.viewport=(0,0,*size)
   if bad:D.black=True
   monitor=d['ui'] and now>=last
   if monitor:last=now+1/30 if now-last>.08 else last+1/30
   # Read GPU time only several submissions later. Never wait for this on the lighting thread.
   if len(R.queries)>=5:
    cost=R.queries.pop(0).elapsed/1000000.
    if 0.<cost<100.:R.budget+=(cost-R.budget)*.14
   if frames%6==0:
    q=R.ctx.query(time=True)
    with q:R.render(D,c,size,monitor)
    R.queries.append(q)
   else:R.render(D,c,size,monitor)
   g.swap_buffers(w)
   if not shown:g.show_window(w);g.focus_window(w);shown=True;rate=now
   if D.pick is not None and now-clock>.45:send(pick=D.pick);clock=now
   frames+=1;period=time.perf_counter()-now;frameMs+=period*1000
   if now-rate>.95:
    fps=round(frames/(now-rate),1);ms=round((now-rate)*1000/frames,2);frameMs=0;frames=0;rate=now;gpu=R.gpu.read()
    slow=slow+1 if fps<55 or R.budget>10.2 else 0
    if slow>=2 and R.q>45 and not c['pattern']:
     R.q=max(45,min(R.q,c['quality'])-10);slow=0;R.lastAdjust=now
    elif fps>58 and 0<R.budget<6.2 and R.q<100 and now-R.lastAdjust>8:
     R.q=min(100,R.q+5);R.lastAdjust=now
   if now-seq>.11:
    seq=now;send(fps=fps,ms=ms if fps else 0,gpu=gpu,output=list(size),render=list(R.custom),mode=mode,displays=screenList,
     gpuMs=round(R.budget,2),shared=R.shared,feed=R.video.name,serial=R.video.number.value,active=D.current,loop=D.loopName,upcoming=D.next,source=D.source,effects=D.fx,layers=D.layers,
     energy=D.level,stage=D.stage,section=D.section,phrase=D.phrase,phase=D.phase,black=D.black,engine=R.ctx.info['GL_RENDERER'])
   deadline=max(now,deadline) + 1/60 if now-deadline>.06 else deadline+1/60
   wait=deadline-time.perf_counter()
   if wait>0:time.sleep(wait)
 finally:
  if R.sender:
   R.out[0].clear();R.share(R.out[0].color_attachments[0],True);R.share(None,False)
  R.ctx.screen.use();R.ctx.screen.clear(0,0,0,1);g.swap_buffers(w);g.terminate()
if __name__=='__main__':
 try:main()
 except Exception:
  log('render',traceback.format_exc());raise

