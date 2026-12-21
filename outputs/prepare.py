"""First installation and read-only checks for this per-user QLC+ console."""
import sys,os,zipfile,xml.etree.ElementTree as ET, json,wave
from pathlib import Path
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT/'Live')
sys.path.insert(0,str(ROOT/'Live'))
import live,render_wall as w,playback_tempo,SpoutGL
from mix import Mixer
from wall import library,scores
from local_qlc import APP
assert APP==ROOT/'App' and (APP/'qlcplus5.exe').is_file()
assert (APP/'Plugins/soundswitch.dll').is_file()
assert (ROOT/'Live/WallVideo/wallvideo.dll').is_file()
assert len(scores)==24 and len(library)==33
workspace=ROOT/'Live/Live.qxw'
if '--install' in sys.argv:
 text=workspace.read_text(encoding="utf-8")
 for name in ['Faded','Save The World']:
  song=ROOT/name/(name+'.wav')
  text=text.replace('>../'+name+'/'+song.name+'</Source>','>'+escape(song.as_posix())+'</Source>')
 workspace.write_text(text,encoding='utf-8')
live.check_patch(repair='--install' in sys.argv)
tree=ET.parse(workspace)
tracks=tree.findall('.//{*}Source')
if len(tracks)!=2:raise RuntimeError('Expected two audio tracks')
for node in tracks:
 path=(workspace.parent/node.text).resolve()
 with wave.open(str(path)) as wav:assert wav.getnframes()>wav.getframerate()*180
print('QLC+ patch, SoundSwitch plugin, controller modules and two audio tracks verified.')
profile=ROOT/'Stream Deck XL/QLC Live XL.streamDeckProfile'
with zipfile.ZipFile(profile) as z:
 pages=[k for k in z.namelist() if '/Profiles/' in k and k.endswith('manifest.json')]
 assert len(pages)==10 and not z.testzip()
 for page in pages:assert len(json.loads(z.read(page))['Controllers'][0]['Actions'])==32
print('Stream Deck XL profile verified. 10 pages, 320 key positions.')
m=Mixer()
if m.s['mediaErrors']:raise RuntimeError('Restore both original show WAV files.')
if not m.s['patchReady']:raise RuntimeError('Check the calibration in Live/physical.json.')
assert m.preview and not m.s['strobing']
if '--install' in sys.argv:
 import shutil
 src=APP/'qml/QtQuick/Controls/Basic'
 dst=APP/'QtQuick/Controls/Basic'
 if not dst.exists():shutil.copytree(src,dst)
if not (APP/'QtQuick/Controls/Basic/ScrollBar.qml').is_file():raise RuntimeError('Missing Qt controls')
# No live ports, MIDI messages, audio playback or visible flashing.
g=w.g
if not g.init():raise RuntimeError('No desktop OpenGL context. Check the display driver.')
try:
 g.window_hint(g.VISIBLE,0);g.window_hint(g.CONTEXT_VERSION_MAJOR,3);g.window_hint(g.CONTEXT_VERSION_MINOR,3);g.window_hint(g.OPENGL_PROFILE,g.OPENGL_CORE_PROFILE)
 win=g.create_window(640,360,'Check',None,None)
 if not win:raise RuntimeError('OpenGL 3.3 required. Install the GPU driver and try again.')
 g.make_context_current(win);g.swap_interval(0)
 r=w.Renderer(True);d=w.Director();m,c=w.demo(d)
 c.update(spout=0,mode=0,black=0,enabled=1,hold=0,freeze=0,master=70,ceiling=85,overall=100,pattern=0)
 d.black=False;d.phase=1.;d.frozen=False;d.dt=1/60
 for i in range(len(library)):
  d.current=i
  r.render(d,c,(640,360),i%2==0)
  if not max(r.out[1].read(components=3)):raise RuntimeError('Empty wall scene: '+library[i][0])
 r.ctx.finish()
 assert r.ctx.error=='GL_NO_ERROR' and max(r.out[2].read(components=3))>0
 print('LED wall verified. All 33 scenes rendered offscreen.')
finally:g.terminate()
print('Console checks passed.')
