"""Build the personal installation media from a clean, provisioned source tree."""
from pathlib import Path
import hashlib, re, zipfile, shutil
base=Path(__file__).resolve().parent
src=base.parent/'outputs'
media=base/'Packages'
media.mkdir(exist_ok=True)
setup=base/'Setup.ps1'
install=setup.read_text(encoding='ascii')
for item in ['Live/WallVideo/wallvideo.dll','App/qlcplus5.exe','App/Plugins/soundswitch.dll',
             'Faded/Faded.wav','Save The World/Save The World.wav','Stream Deck XL/local.qlc.livexl.streamDeckPlugin',
             'Stream Deck XL/QLC Live XL.streamDeckProfile','runtime/Lib/site-packages/numpy/__init__.py']:
 if not (src/item).is_file():raise SystemExit('Missing build input: '+item)
if 'C:/Users/' in (src/'Live/Live.qxw').read_text(encoding='utf8'):
 raise SystemExit('Build from the source workspace with relative audio paths.')
if (src/'App/QtQuick/Controls/Basic/ScrollBar.qml').exists():
 raise SystemExit('Use the clean QLC+ distribution. Runtime QML may contain a session token.')
excluded={'WallCache','__pycache__','Scripts','Include','.git','node_modules'}
with zipfile.ZipFile(media/'Lighting.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(src.rglob('*')):
  if not f.is_file():continue
  path=f.relative_to(src)
  if excluded.intersection(path.parts):continue
  if path.parts[0]=='runtime' and path.parts[:3]!=('runtime','Lib','site-packages'):continue
  if path.name in ('local-client.json','qlc-auth.txt','live-session','uninstall.exe','monitor.moc'):continue
  if path.suffix in ('.log','.jsonl','.tmp','.pyc','.c2s','.msi') or '.autosave.' in f.name:continue
  if path.suffix=='.py':compile(f.read_bytes(),str(path),'exec')
  z.write(f,path.as_posix())
def sha(f):
 with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
for name in ['StreamDeck.msi','VC_redist.x64.exe']:
 if sha(media/name) not in install.lower():raise SystemExit('Missing or mismatched vendor package: '+name)
# Keep the original kit pinned until the media is rebuilt with the V2 plugin.
v2='77A54170CDC243FF734D9CEBE20BF720745DBFF05809248AE3A1ED4C9110A691'
if sha(src/'App/Plugins/soundswitch.dll')==v2.lower():
 install=install.replace('FABAE52891225FE1902B29DC15F89F48C52121181B5D0710BF6EF9F34C1365DA',v2)
for f in [src/'App/qlcplus5.exe',src/'App/Plugins/soundswitch.dll']:
 if sha(f) not in install.lower():raise SystemExit('Check the build and update Setup.ps1 for this binary: '+f.name)
install=re.sub(r"('Lighting.zip'=')[a-fA-F0-9]{64}",lambda m:m[1]+sha(media/'Lighting.zip'),install)
setup.write_text(install,encoding='ascii')
print('Media ready:',base)
