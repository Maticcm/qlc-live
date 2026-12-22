"""Deterministic desk and controller tests. No QLC+, MIDI, USB or visible output."""
import asyncio
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import mix
import surface
import wall
import playback_tempo
import numpy as np


def exercise(m, clock):
    def advance(dt=.025):
        clock[0] += dt
        m.linkTime = clock[0]
        frame = m.frame(clock[0])
        assert all(type(v) == int and 0 <= v <= 255 for v in frame.values())
        assert all(-65 <= x <= 65 and -68 <= y <= 43 for x,y in m.aim)
        return frame

    m.send = lambda key,val: m.event(10 if key==13 else key, 0 if key==13 else val, clock[0], m.send)
    m.act('live')
    m.act('bpm',120)
    m.act('sync')
    for mask, expected in enumerate([255,15,112,6,9,51,76,0,85,170,85]):
        m.act('group',mask)
        assert m.s['mask']==expected
    m.act('group',7)
    for i in range(8):
        m.act('select',i)
        assert m.s['mask']==(2<<i)-1
    m.act('group',1)
    for c in m.s['colors']:
        m.act('color',c)
        assert all(l['a']==c for l in m.s['lanes'][:4])
    assert m.s['lanes'][4]['a']=='6843ff'
    m.act('group',0)
    for key,n in [('slot',8),('look',12),('aim',11),('motion',13),('beat',10),('blend',5),('gobo',6),('pair',8),('zone',6)]:
        for i in range(n):
            m.act(key,i)
            for _ in range(48): advance()
            lane=m.s['lanes'][0]
            if key=='pair':
                assert [lane['a'],lane['b']]==[m.s['colors'][j] for j in mix.cfg['pairs'][i]]
            elif key=='zone':
                assert lane['xy'][1]==[-32,-18,-10,0,20,37][i]
            else: assert lane[key]==i,(key,i)
    for k in ('rate','mrate','brate','crate'):
        for i in range(6 if k=='rate' else 7):
            m.act(k,i)
            advance()
            assert (m.s if k=='rate' else m.s['lanes'][0])[k]==i
    for i in range(6):
        m.act('xy',[i,-i]);m.act('storePos',i)
        m.act('xy',[12,12]);m.act('recallPos',i)
        assert m.s['lanes'][0]['xy']==[i,-i]
    for i in range(8):
        m.act('level',50+i);m.act('storeScene',i)
        m.act('level',30);m.act('recallScene',i)
        assert m.s['lanes'][5]['level']==50+i
        m.act('undo')
        assert m.s['lanes'][5]['level']==30
    m.act('sync')
    for i in range(6):
        m.act('tap');advance(.5)
    assert m.s['bpm']==120 and not m.s['follow']
    m.act('pulseTap')
    for i in range(3):m.act('shorten',1)
    assert m.s['division']==3
    advance(2)
    assert m.s['pulse']==255
    m.act('drop');assert not m.s['pulse']
    m.act('sync');advance(.125)
    m.act('group',1);m.act('loopQuant',2);m.act('loop',[0,'test'])
    advance(.875);m.act('loopRate',3);advance(1)
    assert m.auto.position(m.auto.prev[0])==0
    m.act('group',2);advance(.35);m.act('loop',[12,'test2']);advance(1.65)
    assert abs(m.auto.position(m.auto.prev[4]))<1e-6
    assert abs(m.auto.position(m.auto.prev[0])-8)<1e-6
    for p in range(10):
        m.act('page',p)
        assert m.s['page']==p and m.s['mask']==112 and m.s['loops']==[0]*4+[12]*3+[-1]
    m.act('loopStop');m.act('group',0);m.act('loopRate',2);m.act('loopQuant',0)
    m.act('level',70);m.act('loopColors',0)
    travel=[0.,0.]
    for i,score in enumerate(mix.BOOK):
        m.act('loop',[i,'test'])
        for j in range(80*score[1]+4):
            prev=m.aim[0].copy()
            advance()
            for a in range(2):
                v=abs(m.aim[0][a]-prev[a])/.025
                travel[a]=max(travel[a],v)
                assert v<=(106,80)[a]+.01
            if j%20==0:
                pkt=m.wall.packet(m,clock[0])
                assert pkt['score']['index']==i
                assert pkt['score']['name']==score[0]
        assert m.s['loops']==[i]*8
        m.act('loopStop');advance()
        assert m.s['loops']==[-1]*8
    print('24 full phrases with LED scores, max sampled head 1 deg/s',*[round(x,2) for x in travel])
    m.act('loop',[4,'uiA']);advance();m.act('loopUp','uiA')
    m.act('loop',[7,'uiB']);advance(.72);m.act('loopUp','uiB');advance()
    assert m.s['loops']==[4]*8
    m.act('loopQuant',2);m.act('sync');advance(.13)
    for expected in [6,-1]:
        m.act('loop',[6,'ui6']);advance();m.act('loopUp','ui6')
        assert m.s['queued']==[expected]*8 and m.s['loops']==[4]*8
    m.act('loopQuant',0)
    m.act('loop',[1,'ui1']);advance(.35)
    m.act('loop',[2,'ui2']);advance(.36)
    m.act('loopUp','ui1');advance(.33)
    assert m.s['loops']==[2]*8
    m.act('loopUp','ui2');advance()
    assert m.s['loops']==[4]*8
    m.act('loop',[7,'ui7']);advance(.15)
    m.act('group',1);m.act('loopOff');advance(.55)
    m.act('loopUp','ui7');advance()
    assert m.s['loops']==[-1]*4+[4]*4
    m.act('group',0);m.act('loopStop')
    m.act('loop',[4,'base']);advance()
    m.deckSeen=clock[0];m.act('loop',[8,'xlLost']);advance(.1)
    assert m.s['loops']==[8]*8
    m.act('deckReset');advance()
    assert m.s['loops']==[4]*8
    m.deckSeen=clock[0];m.act('loop',[8,'xlLost']);advance(.1);advance(1.6)
    assert m.s['loops']==[4]*8 and not m.auto.presses
    m.deckSeen=clock[0];m.act('loopMode',1);m.act('loop',[8,'xlA']);advance()
    assert m.s['loops']==[8]*8
    m.deckSeen=clock[0];advance(1.6)
    assert m.s['loops']==[4]*8
    m.act('loopStop');m.act('sync')
    print('Pending cancellation, overlapping holds, group release, XL reconnect and lost key-up passed')
    for _ in range(36000):m.tick(clock[0]+.1);clock[0]+=.1
    assert abs(m.beat-7200)<.0001
    print('1 h synthetic 120 BPM clock error in beats',abs(m.beat-7200))
    for k,v in [('motion',30),('level','bad'),('transition',0),('a','xy'),('strip',[9,1]),('color','ZZZZZZ'),('bpm',float('nan'))]:
        m.act(k,v);advance()
    m.act('black');advance();assert not any(m.sentLevels)
    m.act('black');m.act('stop');advance();assert not any(m.sentLevels)
    print('Selections, controls, memories, tap, pulse, drop, queue, page retention, overrides and blackout passed')


async def midi(m):
    unit=surface.Surface(SimpleNamespace(mix=m,ready=True))
    m.act('group',0)
    for bank,fields in enumerate(surface.FADERS):
        m.act('bank',bank)
        unit.next_display=0;unit.sent.clear();out=[]
        unit.feedback(out.append)
        assert sum(224<=x[0]<=232 for x in out)==9
        assert sum(x[0]==240 for x in out)>=3
        assert sum(x[0]==176 and 48<=x[1]<=55 for x in out)==8
        for i,key in enumerate(fields):
            a,b=surface.RANGES.get(key,(0,100))
            await unit.input([144,surface.TOUCH+i,127])
            m.act('bank',(bank+1)%6)
            assert m.s['bank']==bank
            for value in (0,16383,0,8192):
                await unit.input([224+i,value%128,value//128])
            target=unit.read(key,i)[0]
            assert target==round(a+(b-a)*8192/16383),(bank,i,key,target)
            await unit.input([128,surface.TOUCH+i,0])
            await unit.input([224+i,0,0])
            assert unit.read(key,i)[0]==target
        for n in range(8,24):
            await unit.input([144,n,127]);await unit.input([128,n,0])
            key,v=surface.row(bank,n,m.s)
            if key not in ('freeze','mirror','reverse','endPulse'):
                assert surface.matches(m.s,key,v),(bank,n,key,v)
    for i,k in enumerate(surface.ENCODERS):
        unit.put(k,i,50)
        await unit.input([176,16+i,1])
        assert unit.read(k,i)[0]==51,k
    m.linkTime=mix.time.perf_counter()
    if m.v[14]:m.act('black')
    if not m.armed:m.act('live')
    await unit.input([144,3,127]);assert 3 in m.state()['held']
    m.act('flash',[3,1])
    unit.disconnect();assert not m.touched and 3 in m.state()['held']
    m.act('flash',[3,0]);assert 3 not in m.state()['held']
    m.act('flash',[3,1]);await unit.input([144,3,127])
    m.act('flash',[3,0]);assert 3 in m.state()['held']
    await unit.input([128,3,0]);assert 3 not in m.state()['held']
    print('6 virtual MCU banks, 48 faders, 96 row keys, 8 encoders and motor echo rejection passed')


def accents(clock):
    m=mix.Mixer()
    m.send=lambda k,v:m.event(10 if k==13 else k,0 if k==13 else v,clock[0],m.send)
    def step():
        clock[0]+=.025
        m.linkTime=clock[0]
        m.frame(clock[0])
    m.act('group',4)
    request=dict(stream=123,seq=1,mask=9,side='a',actions=[['xy',[3,10]]])
    assert m.dragActions(request)==request['actions']
    m.act('group',3)
    assert not m.dragActions(dict(request,seq=3))
    assert not m.dragActions(dict(request,mask=6,seq=2))
    m.act('side','b')
    assert not m.dragActions(dict(request,mask=6,seq=4,actions=[['rgb',[0,0]]]))
    assert m.dragActions(dict(request,seq=5,actions=[['gm',83]]))==[['gm',83]]
    assert m.s['mask']==6 and m.s['side']=='b'
    m.act('group',0);m.act('level',0);m.act('hit',100)
    m.act('flash',[8,1]);m.act('solo',1)
    assert not m.flash and not m.s['solo']
    m.act('live');step()
    assert not any(m.sentLevels)
    for external in (False,True):
        m.act('flash',[8,1]);m.act('solo',1)
        for _ in range(6):step()
        assert any(m.sentLevels) and m.s['solo']
        if external:m.event(14,255,clock[0],m.send)
        else:m.act('black')
        m.act('flash',[9,1]);m.act('solo',1)
        assert not m.flash and not m.s['solo']
        step();m.act('black');step()
        assert not any(m.sentLevels) and not m.state()['held']
    m.act('level',50);step()
    assert any(m.sentLevels)
    m.act('black');step();assert not any(m.sentLevels)
    m.act('black');step();assert any(m.sentLevels)
    m.act('flash',[8,1]);m.act('solo',1);step()
    clock[0]+=1.6;m.frame(clock[0])
    assert not m.flash and not m.s['solo']
    print('Blackout, stop, link expiry, clean return and live look restoration passed')


def transport(m,clock):
    """Cover native show ownership and the first frame back in the live mixer."""
    with patch.object(mix,'show_media',return_value={}):
        m.act('show',61)
        w=m.wall
        now=clock[0]
        assert w.packet(m,now)['black'] and m.state()['showMs']==0
        w.begin=now-20
        w.ext=now
        w.dm=[[122,31,32,33] for _ in range(8)]
        w.pan=[[p,12.] for p in (5.,2.,-2.,-5.)]
        assert m.state()['showMs']==20000 and m.s['meters'][0]>0
        m.act('show',161)
        assert not any(m.state()['meters']) and not m.s['showMs']
        assert w.packet(m,now)['black'] and not any(w.packet(m,now)['light'][0])
        w.begin=now-1
        w.ext=now
        assert m.state()['showMs']==1000
        clock[0]+=.5
        assert not any(m.state()['meters']) and m.s['showMs']==1500
        assert w.packet(m,clock[0])['black']
        w.ext=clock[0]
        m.act('live')
        assert m.aim==w.pan and not any(any(row) for row in m.vel)
        clock[0]+=.02
        m.frame(clock[0])
        assert all(abs(q-z)<.65 for a,b in zip(m.aim,w.pan) for q,z in zip(a,b))
        m.act('stop')
    print('Show handoff, meter expiry, continuous timer and return pose passed')


def wall_handoff(m,clock):
    """A beat-quantized GO should never show the underlying standby scene."""
    from director import Director
    m.act('group',0);m.act('live');m.act('sync')
    m.act('loopMode',0);m.act('loopQuant',0)
    m.act('loop',[0,'test']);clock[0]+=.12;m.frame(clock[0])
    w=m.wall
    w.c.update(linkLoops=1,transition=7,live=25,cue=26,auto=0,delay=100)
    start=clock[0]
    first=w.packet(m,start)
    assert first['c']['live']==29
    m.act('wall',['go',0])
    wait=w.packet(m,start+.03)
    assert wait['c']['live']==29 and w.pending==26
    after=w.packet(m,start+.55)
    assert after['c']['live']==26 and not after['score']
    d=Director()
    d.queue.append(wait);d.frame(start+.03)
    d.queue.append(after);d.frame(start+.55)
    assert d.current==29 and d.transition==first['c']['transition']
    d.frame(start+.66)
    assert d.current==26 and d.transition==7
    m.act('stop')
    print('Quantized manual take and delayed wall transition passed')


def show_score(m,clock):
    from director import Director
    w=m.wall
    w.c.update(live=25,hold=0,auto=1,transition=0,delay=0)
    director=Director()
    for show,rows in wall.show_cues.items():
        w.begin=clock[0]
        m.s['show']=show
        w.pan=m.aim;w.dm=[[110,120,240,240]]*8
        for i,(at,scene,transition,duration) in enumerate(rows):
            assert not i or at>rows[i-1][0]
            if i:
                w.ext=w.begin+at-.001
                assert w.packet(m,w.ext)['c']['live']==rows[i-1][1]
            clock[0]=w.ext=w.begin+at+.001
            packet=w.packet(m,w.ext)
            director.queue.append(packet);director.frame(w.ext)
            assert director.current==scene and director.transition==transition
            assert director.next==(rows[i+1][1] if i+1<len(rows) else 25)
            assert director.pick is None and w.c['live']==25
        m.s['show']=0
        assert w.packet(m,clock[0]+.01)['c']['live']==25
        clock[0]+=1.
    m.s['show']=61
    w.begin=w.ext=clock[0]
    assert w.packet(m,w.ext)['c']['live']==26
    w.change('hold',1,0,90)
    clock[0]+=55.;w.ext=clock[0]
    assert w.packet(m,w.ext)['c']['live']==26
    w.change('hold',0,0,90)
    assert w.packet(m,w.ext)['c']['live']==29
    w.change('cue',25,0,90);w.change('go',0,0,90)
    assert w.packet(m,w.ext)['c']['live']==25 and not w.c['auto']
    w.change('auto',1,0,90)
    assert w.packet(m,w.ext)['c']['live']==29
    m.act('stop')
    print('Both wall scores, 26 cue boundaries, Hold, manual GO, rejoin and program return passed')


def failures(d):
    import live
    import socket
    import wave
    import json
    from unittest.mock import AsyncMock
    for port in (18490,18495):
        with socket.socket() as sock, patch.object(live,'check_patch',side_effect=AssertionError):
            sock.bind(('127.0.0.1',port))
            sock.listen()
            try:asyncio.run(live.run())
            except RuntimeError as err:assert str(port) in str(err)
            else:raise AssertionError(port)
    xml=d/'test.qxw'
    xml.write_text('<Workspace><Function Type="Audio" ID="60"><Source>missing.wav</Source></Function>'
                   '<Function Type="Audio" ID="160"><Source>short.wav</Source></Function></Workspace>')
    with wave.open(str(d/'short.wav'),'wb') as w:
        w.setparams((1,2,44100,0,'NONE','NONE'))
        w.writeframes(bytes(200))
    assert set(mix.show_media(xml))=={'61','161'}
    wall.settings.write_text(json.dumps(dict(echo=1,regionR=240)))
    assert wall.Wall().c['echo']==1 and wall.Wall().c['regionR']==240
    wall.settings.write_text('{}')
    m=mix.Mixer()
    assert m.wall.c['echo']==0 and m.wall.c['regionR']==112
    for name,value in [('bind',[0]),('primary',3),('cue','bad'),('map',['pulse',1,None]),('width',float('inf'))]:
        m.act('wall',[name,value])
    assert m.wall.c['width']==1920 and m.wall.c['cue']==23
    for i in range(len(wall.library)):
        m.act('wall',['cue',i]);m.act('wall',['go',0])
        assert m.wall.pending==i
    m.act('outputRoute','Micro')
    m.act('usbStatus','Streaming')
    for live_on,black,good in [(0,0,False),(1,1,False),(1,0,True)]:
        m.armed=m.v[10]=live_on
        m.v[14]=black
        m.act('derby',1)
        assert m.s['derby']==good
    m.act('usbStatus','Lost')
    assert not m.s['derby']
    async def crash():
        async def fail(*a,**kw):raise OSError('synthetic failure')
        wait=asyncio.sleep
        async def fast(_):await wait(0)
        with patch.object(wall,'P',d),patch.object(wall,'cache',d/'cache'),patch.object(wall,'log'), \
             patch.object(asyncio,'create_subprocess_exec',AsyncMock(side_effect=fail)) as create,patch.object(asyncio,'sleep',fast):
            task=asyncio.create_task(m.wall.run(m))
            for _ in range(20):await wait(0)
            assert m.wall.idle and create.await_count==3
            m.wall.change('restart',1,0,120)
            for _ in range(20):await wait(0)
            assert m.wall.idle and create.await_count==6
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)
    asyncio.run(crash())
    print('Busy ports, track faults, wall restore, simulated GPU worker failure and FX interlocks passed')


def main():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for k in ('memory','custom','lastMix'):setattr(mix,k,d/(k+'.json'))
        wall.settings=d/'wall.json'
        mix.memory.write_text('{');mix.lastMix.write_text('{"lanes":[]}')
        mix.custom.write_text('["invalid"]')
        wall.settings.write_text('{"bindings":[],"live":777,"mapping":{"bass":[1]}}')
        clock=[100.]
        with patch('time.perf_counter',lambda:clock[0]):
            m=mix.Mixer()
            assert len(m.wall.c['bindings'])==24 and m.wall.c['live']==25
            assert not m.s['resume'] and len(m.s['saved'])==6
            m.auto.base[0]=(0,0,1);m.act('recallScene',0);assert m.auto.base[0]
            m.auto.clear(255)
            accents(clock)
            exercise(m,clock)
            m.saveMix();assert mix.Mixer().s['resume']
            transport(m,clock);wall_handoff(m,clock);show_score(m,clock)
        asyncio.run(midi(m))
        failures(d)
        for bpm in (90,120,128,140,155):
            rate=48000
            t=np.arange(rate*10)/rate%(60/bpm)
            audio=np.exp(-55*t)*np.sin(2*np.pi*90*t)
            measured=playback_tempo.detect(audio.astype('f'),rate)
            print('Synthetic kicks',bpm,measured)
            assert measured and abs(measured[0]-bpm)<1
        assert playback_tempo.detect(np.zeros(480000,'f'),48000) is None
        print('Regression checks passed')


if __name__=='__main__':main()
