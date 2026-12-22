"""Isolated Windows Qt Quick pointer/keyboard tests. No QLC+, MIDI or DMX output."""
from pathlib import Path
import asyncio,shutil,tempfile,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'outputs/Live'))
import mix,wall

async def run():
    qt=Path(os.environ['QT_ROOT'])
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        mix.wookieFile=d/'wookie-default.json'
        mix.memory=d/'memory.json'
        mix.custom=d/'colors.json'
        mix.lastMix=d/'last-mix.json'
        wall.settings=d/'wall.json'
        m=mix.Mixer()
        m.s['audioEnabled']=False
        m.v[14]=0
        m.send=lambda k,v:m.event(10 if k==13 else k,0 if k==13 or (k==10 and m.v[10]) else v,mix.time.perf_counter(),m.send)
        server=await asyncio.start_server(m.http,'127.0.0.1',0)
        async with server:
            port=server.sockets[0].getsockname()[1]
            assert port!=18495
            for src in mix.P.glob('*.qml'):
                text=src.read_text().replace('127.0.0.1:18495','127.0.0.1:'+str(port))
                if src.name=='Deck.qml':
                    text=text.replace('id: deck','id: deck\n readonly property var snapshot:s',1)
                (d/src.name).write_text(text)
            shutil.copytree(mix.P/'Glyphs',d/'Glyphs')
            test=Path(__file__).with_name('tst_live.qml')
            (d/test.name).write_text(test.read_text().replace('TEST_TOKEN',mix.key))
            env=dict(os.environ,QT_QPA_PLATFORM='offscreen',QT_QUICK_BACKEND='software',QML_DISABLE_DISK_CACHE='1',QML_IMPORT_PATH=os.environ.get('VIDEO_ROOT',str(mix.P)))
            proc=await asyncio.create_subprocess_exec(str(qt/'bin/qmltestrunner.exe'),'-input',str(d/test.name),'-o',str(d/'results.txt')+',txt',cwd=d,env=env)
            async def frames():
                while True:
                    m.frame(mix.time.perf_counter())
                    await asyncio.sleep(.02)
            task=asyncio.create_task(frames())
            try:
                code=await asyncio.wait_for(proc.wait(),35)
                if not (d/'results.txt').exists():raise RuntimeError('No QtTest results')
                print((d/'results.txt').read_text(encoding='utf8', errors='replace'))
                if code:raise SystemExit(1)
                restored=mix.Mixer()
                assert restored.s['wookieDefault']==list(range(1,8))
                assert not restored.s['laserOn']
                for bad in ([],mix.wookieDraft,[1,1,0,0,0,0,128],[True,1,0,0,0,0,0],[14,1,0,0,0,0,0],[1,0,0,0,0,0,0]):
                    try:mix.checked_wookie(bad)
                    except ValueError:continue
                    raise AssertionError('Accepted malformed cue')
                print('Disarmed local default restored in a fresh mixer')
            finally:
                task.cancel()
                if proc.returncode is None:proc.kill();await proc.wait()
asyncio.run(run())
