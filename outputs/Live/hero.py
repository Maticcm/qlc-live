import os
"""Production material passes. Archive shaders and show routing live outside this file."""
from pathlib import Path
import math
import moderngl as gl
from PIL import Image,ImageFont,ImageDraw
P=Path(__file__).parent
mesh={23:(36,24*6),25:(288*40*6,1),27:(36,512),28:(36,24*5),29:(220*116*6,2),30:(288*40*6,1),32:(220*116*6,1)}
class Hero:
 def __init__(self,ctx,tri):
  self.ctx=ctx;self.bank={};self.label='';self.atlas=None
  src=(P/'hero.glsl').read_text(encoding='utf8')
  def shader(kind):return '#version 330\n#define '+kind+'\n'+src
  for key,vert,frag in [('sky',tri,'SKY'),('objects',shader('MESH'),'SURFACE'),('points',shader('DUST'),'SPARK'),('rays',tri,'VOLUME')]:
   prog=ctx.program(vertex_shader=vert,fragment_shader=shader(frag))
   self.bank[key]=(prog,ctx.vertex_array(prog,[]))
 def lettering(self,text):
  if self.label==text and self.atlas:return
  text=text.strip()[:18] or 'DANCE'
  w,h=1536,448
  atlas=Image.new('L',(w,h*9));pen=ImageDraw.Draw(atlas)
  for i,s in enumerate([text.upper()]+[str(j) for j in range(1,9)]):
   font=ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts/bahnschrift.ttf'),480)
   x,y,b,d=pen.textbbox((0,0),s,font=font)
   font=font.font_variant(size=max(20,int(480*min(w*.97/(b-x),h*.70/(d-y)))))
   x,y,b,d=pen.textbbox((0,0),s,font=font)
   pen.text((w/2-(x+b)/2,(i+.5)*h-(y+d)/2),s,font=font,fill=255)
  if self.atlas:self.atlas.release()
  self.atlas=self.ctx.texture(atlas.size,1,atlas.tobytes());self.atlas.build_mipmaps(0,4)
  self.label=text
 def update(self,D,c,ar):
  self.lettering(c.get('headline','DANCE'))
  self.params=dict(t=D.t,ar=ar,zoom=c['scale']*.01*(1.+.39*(D.ratio-1)),roll=c['rotation']*math.pi/180+D.spin*.53,
    beat=D.beat,high=D.hi,detail=D.detail,drive=D.drive,energy=D.energy,build=D.tension,release=D.reveal,
    impact=D.impact,rest=D.rest,openGate=D.openness,breath=.5+.5*math.sin(D.t*.72),turn=D.spin,
    bar=D.bar,hit=min(1.,D.kick*.63+D.env['pulse']*.74+D.env['accent']*.51),ink=D.spatial,travel=D.age-D.start,
    cam=c['camera']*.01,offset=tuple(x*.71 for x in D.offset),lights=D.light4,columns=tuple(x*D.columnGain for x in D.columns),aim=D.aim4,A=D.pal[0],B=D.pal[1],title=5,word=D.word)
 def draw(self,i,target):
  ctx=self.ctx
  args=dict(self.params,scene=i,pixel=2./target.height)
  def render(key,n,count=1):
   p,vao=self.bank[key]
   for k,v in args.items():
    if k in p:p[k].value=v
   vao.render(mode=gl.POINTS if key=='points' else gl.TRIANGLES,vertices=n,instances=count)
  self.atlas.use(5)
  render('sky',3)
  if i in mesh:
   ctx.enable(gl.DEPTH_TEST)
   render('objects',*mesh[i])
   ctx.disable(gl.DEPTH_TEST)
  if i in (24,25,26,27,28,30,31,32):
   ctx.enable(gl.BLEND)
   if i==28:render('rays',3)
   render('points',52000 if i==24 else 61000 if i==26 else 1570 if i==31 else 3250)
   ctx.disable(gl.BLEND)
  if target.height>=180:target.color_attachments[0].build_mipmaps(0,5)

