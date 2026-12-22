"""Package project code and built controller artifacts. Never copy a runtime or private media."""
from pathlib import Path
import hashlib
import re
import sys
import zipfile

here = Path(__file__).resolve().parent
repo = here.parent
outputs = repo/'outputs'
live = outputs/'Live'
dll = Path(sys.argv[1]) if len(sys.argv)>1 else repo/'work/plugin-build/soundswitch/soundswitch.dll'
sha = hashlib.sha256(dll.read_bytes()).hexdigest().upper()
if sha not in (here/'Setup.ps1').read_text(encoding='ascii'):
    raise SystemExit('Verify the native build and pin its SHA256 in Setup.ps1 first.')
bundle = here/'QLC-Live-1.5.2.zip'
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for folder in (live,live/'Fixtures',outputs/'Stream Deck XL'):
        for f in sorted(folder.iterdir()):
            if not f.is_file():continue
            if not (folder.name=='Stream Deck XL' and f.suffix=='.png') and f.suffix not in {'.py','.qml','.glsl','.qxf','.md','.streamDeckPlugin','.streamDeckProfile'}:continue
            if f.suffix=='.py':compile(f.read_bytes(),str(f),'exec')
            z.write(f,f.relative_to(outputs).as_posix())
    z.write(outputs/'prepare.py','prepare.py')
    z.write(dll,'App/Plugins/soundswitch.dll')
    for f in ('LICENSE','THIRD_PARTY_NOTICES.md'):
        z.write(repo/'work/plugin-build-source'/f,'Notices/'+f)
    for f in ('QUALITY_REPORT.md','QUALITY_AUDIT.md'):
        z.write(repo/f,f)
    for f in sorted((repo/'Documentation/QA').iterdir()):
        if f.suffix not in ('.png','.jpg'):continue
        z.write(f,'Documentation/QA/'+f.name)
    for f in sorted((repo/'Documentation').glob('*.md')):
        z.write(f,'Documentation/'+f.name)
with zipfile.ZipFile(bundle) as z:
    assert not z.testzip()
    assert 'Stream Deck XL/local.qlc.livexl.streamDeckPlugin' in z.namelist()
    assert 'Stream Deck XL/QLC Live XL.streamDeckProfile' in z.namelist()
script=here/'Update.ps1'
text=script.read_text(encoding='ascii')
digest=hashlib.sha256(bundle.read_bytes()).hexdigest().upper()
script.write_text(re.sub(r"(?m)^\$digest = '[A-F0-9]+'",lambda m:"$digest = '"+digest+"'",text),encoding='ascii')
print(bundle.name,digest)
