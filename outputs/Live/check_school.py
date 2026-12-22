"""Run from the installed Live folder or a checkout. Does not open DMX or audio."""
from pathlib import Path
import time
import xml.etree.ElementTree as ET
import mix
from autoloops import BOOK

def check_depth():
    m = mix.Mixer()
    m.send = lambda *args: None
    m.act('outputRoute', 'Micro')
    m.armed = 1
    m.v[10] = 255
    m.act('group', 0)
    m.act('level', 100)
    t = m.last = m.linkTime = time.perf_counter()
    for _ in range(60):
        t += .04
        m.frame(t)
    m.linkTime = t
    assert m.frame(t)[131] == 0 and m.state()['meters'][7] == 0
    assert mix.rig_color(1,'008aff') == '00ffff'
    assert mix.rig_color(0,'008aff') == '0000ff'
    assert mix.rig_color(7,'00cc00') == '00ff00'
    assert mix.rig_color(5,'aabbcc') == 'aabbcc'
    m.act('derby', 1)
    assert not m.s['derby']
    m.act('usbStatus','Streaming')
    m.act('derby', 1)
    assert m.frame(t)[131] > 0 and m.frame(t)[135]==140
    for value in (64,200,140):
        m.act('derbyIndex',value)
        assert m.frame(t)[135]==value
    for lead in (0,2,1):
        m.act('fxLead',lead)
        assert m.state()['fxLead']==lead
    m.act('gate', 1)
    assert m.s['strobing']
    masters = (161, 225, 257, 193, 121, 101, 111, 131)
    for hz in (1, 2.5, 2.6, 6, 12, 20):
        m.act('strobeRate', hz)
        for depth in (0, 25, 50, 75, 100):
            m.act('strobeDepth', depth)
            for phase in (.25, .5, .99, 0):
                m.last = t
                m.gatePhase = phase
                frame = m.frame(t)
                for i, address in enumerate(masters):
                    base = m.wall.base[i]
                    assert base > 0, (i, base)
                    assert frame[address] == base
                    expected = base if phase < .5 else round(base*(100-depth)/100)
                    assert m.sentLevels[i] == expected, (hz, depth, phase, i)
    m.act('gate', 0)
    m.act('group', 2)
    m.act('gate', 1)
    m.last = t
    m.gatePhase = .75
    frame = m.frame(t)
    assert m.sentLevels[4:7] == [0]*3
    assert m.state()["gateMask"] == 112
    m.act('fxStrobe',False)
    m.last=t
    m.gatePhase=0
    m.frame(t)
    assert m.sentLevels[7]==0 and not m.state()['whitePulse']
    assert m.sentLevels[4]>0 and m.s['derby']
    m.act('fxStrobe',True)
    m.last=t
    m.gatePhase=0
    m.frame(t)
    assert m.sentLevels[7]>0 and m.state()['whitePulse']
    assert all(frame[a] > 0 for a in masters[:4] + masters[7:])
    m.act('strobeOff')
    assert all(m.frame(t)[a] > 0 for a in masters)

def check():
    check_depth()
    m = mix.Mixer()
    m.send = lambda *args: None
    m.act('group', 2)
    assert m.s['mask'] == 112
    m.act('gate', 2)
    assert not m.s['strobing']
    m.act('outputRoute', 'Micro')
    m.act('derby', 1)
    m.armed = 1
    m.v[10] = 255
    t = time.perf_counter()
    m.linkTime = t
    m.act('smartGate', ['ui', 1])
    assert m.s['strobing']
    m.act('smartGate', ['ui', -1])
    assert not m.s['strobing']
    m.act('smartGate', ['ui', 1])
    m.act('smartGate', ['ui', 0])
    assert m.s['locked']
    m.act('black')
    assert not m.s['strobing']
    m.act('derby', 1)
    assert not m.s['derby']
    m.act('usbStatus','Streaming')
    m.act('derby', 1)
    m.event(10,0,t,m.send)
    m.event(10,255,t,m.send)
    assert m.s['derby']
    m.event(14,255,t,m.send)
    assert not m.s['derby']
    m.event(14,0,t,m.send)
    assert m.s['derby']
    m.act('derby',0)
    m.event(14,255,t,m.send)
    m.event(14,0,t,m.send)
    assert not m.s['derby']
    m.act('derby',1)
    m.act('usbStatus','Lost')
    m.act('usbStatus','Streaming')
    assert not m.s['derby']
    m.act('derby',1)
    assert len(BOOK) == 24
    for k, score in enumerate(BOOK):
        m.s['mask'] = 255
        m.auto.clear(255)
        m.auto.command('loop', [k, str(k)], m.beat, t)
        active=0
        for step in range(120):
            t += .04
            frame = m.frame(t)
            if m.s["loops"][7]==k and frame[131] and m.auto.position(m.auto.prev[7])%8>=1:active+=1
            assert all(0 <= v <= 255 for v in frame.values())
            assert not any(frame.get(c) for c in range(301, 310))
        assert k in m.s['loops'], score[0]
        assert active, score[0]
    m.act('stop')
    assert not m.s['derby']
    m.act('bpm', 127)
    m.act('qlcBpm', 132)
    assert m.s['bpm'] == 127
    m.act('follow', 1)
    assert m.s['bpm'] == 132
    assert abs(mix.tempo([0, .5, 1, 1.5], 155) - 120) < .1
    m.act('sync')
    assert m.beat == 0
    root = ET.parse(Path(__file__).with_name('Live.qxw'))
    assert {61, 161} <= {int(s.get('ID')) for s in root.findall('.//{*}Function[@Type="Show"]')}
    steps = root.findall('.//{*}Function[@Type="Sequence"]/{*}Step')
    assert steps
    for step in steps:
        fields = step.text.split(':')
        for fixture, data in zip(fields[::2], fields[1::2]):
            pairs = list(map(int, data.split(',')))
            assert len(pairs) % 2 == 0 and all(0 <= v <= 255 for v in pairs[1::2])
            if fixture == '204':
                assert all(i < 4 for i in pairs[::2]), "FX arm bus collision"
    print(f"24 loops, controls, tempo and {len(steps)} sequence steps passed")

if __name__ == '__main__':
    check()
