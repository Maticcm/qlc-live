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
    async def press(n):
        await unit.input([144,n,127])
        await unit.input([128,n,0])
    def feedback():
        out=[]
        unit.next_display=0
        unit.feedback(out.append)
        return out
    def resolve():
        for i in range(8):m.auto.resolve(i,m.beat,mix.time.perf_counter())
    m.linkTime=mix.time.perf_counter()
    if m.v[14]:m.act('black')
    if not m.armed:m.act('live')
    for bank,fields in enumerate(surface.FADERS):
        m.act('bank',bank)
        unit.next_display=0;unit.sent.clear();out=[]
        unit.feedback(out.append)
        assert sum(224<=x[0]<=232 for x in out)==9
        assert sum(x[0]==240 for x in out)>=3
        assert sum(x[0]==176 and 48<=x[1]<=55 for x in out)==8
        assert len([x for x in out if x[:6]==surface.MCU_HEADER+[18] and len(x)==64])==2
        assert surface.MCU_HEADER+[114]+surface.COLORS[bank]+[247] in out
        assert sum(x[0]==176 and 64<=x[1]<=75 for x in out)==12
        assert not any(x[0] in (240,224,225,226,227,228,229,230,231,232) for x in feedback())
        for i,key in enumerate(fields):
            a,b=surface.RANGES.get(key,(0,100))
            await unit.input([144,surface.TOUCH+i,127])
            m.act('bank',(bank+1)%len(surface.FADERS))
            assert m.s['bank']==bank
            for value in (0,16383,0,8192):
                await unit.input([224+i,value%128,value//128])
            target=unit.read(key,i)[0]
            assert target==round(a+(b-a)*8192/16383),(bank,i,key,target)
            await unit.input([128,surface.TOUCH+i,0])
            await unit.input([224+i,0,0])
            assert unit.read(key,i)[0]==target
        for i,k in enumerate(surface.KNOBS[bank]):
            lo,hi=surface.RANGES.get(k,(0,100))
            unit.put(k,i,lo)
            await unit.input([176,16+i,1])
            assert unit.read(k,i)[0]==lo+max(1,round((hi-lo)/128)),(bank,i,k)
            await unit.input([176,16+i,65])
            assert unit.read(k,i)[0]==lo
            unit.put(k,i,hi)
            feedback()
            assert unit.sent['v',i]==[176,48+i,43]
        if bank<6:
            for n in range(8,24):
                await press(n)
                key,v=surface.row(bank,n,m.s)
                if key not in ('freeze','mirror','reverse','endPulse'):
                    assert surface.matches(m.s,key,v),(bank,n,key,v)
        elif bank==6:
            m.act('loopQuant',0)
            for page in range(2):
                assert m.s['loopBank']==page
                for n in range(8,20):
                    await press(n)
                    resolve()
                    assert m.s['loops']==[12*page+n-8]*8,(page,n,m.s['loops'])
                    feedback()
                    assert unit.sent['b',n][2]==127
                await press(20)
            await press(21);await press(22)
            assert m.s['loopMode'] and m.s['loopReverse']
            await unit.input([144,8,127]);resolve()
            assert m.s['loops']==[0]*8
            await press(47)
            assert m.s['bank']==7
            await unit.input([128,8,0]);resolve()
            assert m.s['loops']==[23]*8
            await press(46);await press(23);resolve()
            assert m.s['loops']==[-1]*8
            await press(21)
            m.act('loopQuant',2);m.beat=1.5
            await press(8);resolve();feedback()
            assert unit.sent['b',8][2]==1
            await press(83);resolve()
            assert m.s['queued']==[-1]*8
        else:
            c=m.wall.c
            c.update(freeze=0,hold=0)
            for n in range(8,16):
                await press(n)
                assert m.wall.pending==n-8
                feedback()
                assert unit.sent['b',n][2]==1
            for n,field in enumerate(surface.WALL_KEYS,16):
                if field in ('prev','next'):
                    m.wall.pending=-1
                    await press(n)
                    assert m.wall.pending>=0
                else:
                    before=c[field]
                    await press(n);assert c[field]==1-before
                    await press(n);assert c[field]==before
    for note,bank in surface.ASSIGN.items():
        await press(note);feedback()
        assert m.s['bank']==bank and unit.sent['b',note][2]==127
    await press(40)
    for i,mask in enumerate((255,15,112,6,9,51,76,0)):
        await press(32+i);feedback()
        assert m.s['mask']==mask and unit.sent['b',32+i][2]==127
    for i in range(8):
        await press(24+i);feedback()
        assert unit.sent['b',24+i][2]==127
    # Fixed functions and the second color palette.
    for bank in (0,2):
        m.act('bank',bank)
        for j in range(8):
            await press(54+j);feedback()
            assert unit.sent['b',54+j][2]==127
    for note,mask in ((62,85),(63,170),(64,85)):
        await press(note);assert m.s['mask']==mask
    await press(32)
    side=m.s['side'];await press(65);assert side!=m.s['side']
    blend=m.s['lanes'][0]['blend'];await press(66)
    assert m.s['lanes'][0]['blend']==(blend+1)%5
    for note in range(67,74):
        await press(note);feedback()
        assert unit.sent['b',note][2]==127,note
    for n,key in ((50,'frozen'),(51,'darkMove')):
        before=m.s[key];await press(n);assert before!=m.s[key]
        await press(n)
    for n in range(96,101):await press(n)
    assert m.s['lanes'][0]['xy']==[0,0]
    await press(102);assert unit.knobs(2)==surface.ENCODERS
    await press(102);assert unit.knobs(2)==surface.FADERS[2]
    await press(103);feedback()
    assert m.s['mute']==255 and unit.sent['b',0][2]==1
    await press(103);assert not m.s['mute']
    await press(40)
    for n in (*range(8),95):
        await unit.input([144,n,127]);feedback()
        assert unit.sent['b',n][2]==127,n
        await unit.input([144,n,0]);feedback()
        assert unit.sent['b',n][2]==0
    await press(90);assert 9 in m.state()['held']
    # SCRUB+jog presets the rate without touching Follow, starting a gate or toggling fine.
    m.linkTime=mix.time.perf_counter()
    before=m.s['bpm'],m.s['follow']
    m.act('strobeRate',6)
    await unit.input([144,101,127]);await unit.input([176,60,3])
    await unit.input([144,101,0])
    assert not unit.fine and not m.s['strobing'] and m.s['hz']==6.3
    assert (m.s['bpm'],m.s['follow'])==before
    m.act('smartGate',['mcu',1])
    assert not m.s['strobing']
    await unit.input([144,79,127]);await unit.input([144,79,127])
    assert m.heldGate and m.gateMask==m.s['mask']
    await unit.input([128,79,0]);feedback()
    assert m.s['locked'] and unit.sent['b',79][2]==unit.sent['b',80][2]==127
    await unit.input([176,60,65]);assert m.s['hz']==6.2 and m.s['bpm']==before[0]
    await press(79);assert not m.s['strobing']
    await unit.input([144,79,127])
    assert m.smart[0]=='mcu'
    m.smart=('mcu',m.smart[1]-.4)
    await unit.input([144,79,0]);assert not m.s['strobing']
    for n in (80,82):
        await unit.input([144,79,127]);await press(n);await unit.input([144,79,0])
        assert not m.s['strobing']
    await press(79);unit.disconnect();assert not m.s['strobing']
    await press(86);await press(79);assert not m.s['strobing']
    await press(86)
    await press(74);assert m.s['pulse']==m.s['mask']
    for _ in range(5):await press(75)
    assert m.s['division']==3
    for _ in range(7):await press(76)
    assert m.s['division']==-2
    await press(78);assert not m.s['pulse'] and m.s['division']==0
    print('MCU strobe preset, latch, hold, cancel, blackout, disconnect and pulse buttons passed')
    for n in (79,80,82):
        m.s.update(strobing=True,locked=True)
        await press(n)
        assert not m.s['strobing']
    for n in (88,92):
        m.act('motion',4);await press(n)
        assert not m.s['lanes'][0]['motion']
    m.act('storeScene',1);m.act('level',41);m.act('recallScene',1)
    await press(81);assert m.s['lanes'][0]['level']==41
    await press(91);assert not m.armed
    await press(94);assert m.armed
    # Another surface moves a touched fader. Reacquire before writing again.
    m.act('strip',[0,50])
    await unit.input([144,104,127]);await unit.input([224,0,64])
    m.act('strip',[0,90])
    await unit.input([224,0,65])
    assert unit.read('strip',0)[0]==90
    assert not any(x[0]==224 for x in feedback())
    await unit.input([224,0,116]);await unit.input([144,104,0])
    assert unit.read('strip',0)[0]==91
    await unit.input([144,112,127])
    for p in (0,127,64):await unit.input([232,0,p])
    await unit.input([128,112,0]);feedback()
    assert m.s['gm']==50
    await press(101);m.act('bpm',120);await unit.input([176,60,1])
    assert m.s['bpm']==120.1
    await press(101);await unit.input([176,60,65])
    assert m.s['bpm']==119.1
    m.act('rate',2);await press(48);assert m.s['rate']==1
    await press(49);assert m.s['rate']==2
    for n in (74,75,76,77,78,87,89):await press(n)
    assert not m.s['pulse']
    unit.qlc.ready=False;assert feedback()==[] and not unit.sent
    unit.qlc.ready=True;assert sum(224<=x[0]<=232 for x in feedback())==9
    await press(86);assert m.v[14]
    await press(86);assert not m.v[14]
    with patch.object(mix,'show_media',return_value={}):
        for note,show in ((84,61),(85,161)):
            await press(note);feedback()
            assert m.s['show']==show and unit.sent['b',note][2]==127
    await press(93);assert not m.s['show']
    await press(94);assert m.armed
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
    await press(52);m.act('loopQuant',0);m.act('loopMode',1)
    await unit.input([144,8,127]);assert m.auto.holds
    unit.disconnect();assert not m.auto.holds and not unit.sent
    assert sum(224<=x[0]<=232 for x in feedback())==9
    print('8 MCU banks, 64 strip faders, MAIN, 64 encoder assignments, 24 loops, wall and reconnect passed')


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
            # Exercise real socket detection without probing a running production desk.
            sock.bind(('127.0.0.1',0))
            sock.listen()
            probe=live.busy
            def isolated(requested=18490):
                return requested==port and probe(sock.getsockname()[1])
            with patch.object(live,'busy',isolated):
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
