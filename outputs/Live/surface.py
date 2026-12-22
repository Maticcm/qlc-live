"""MC-mode X-Touch. Every input writes to the shared console and every lamp reads it."""
import re
import sys
import time

from mix import P, slots, clamp, cfg, masks, wall

sys.path.insert(0, str(P.parent / 'QLC DJ'))
import controllers as legacy
from controllers import MCU_HEADER, TOUCH

# Physical order is TRACK, PAN, EQ, SEND, PLUG-IN, INST on the full-size X-Touch.
ASSIGN = {40: 0, 42: 4, 44: 2, 41: 1, 43: 3, 45: 5, 52: 6, 53: 7}
WALL = ('master','speed','complexity','scale','rotation','camera','contrast','sync')
WALL_FINE = ('duration','transition','tint','direction','beat','bass','high','sensitivity')
LOOPS = ('loopEnergy','loopSize','loopPhase','loopRate','loopQuant','loopFade','loopRelease','pulseDepth')
WALL_KEYS = ('auto','hold','freeze','linkLoops','follow','prev','next','black')
ENCODERS = ('level', 'travel', 'depth', 'phase', 'attack', 'release', 'fade', 'hit')
FADERS = (
    ('strip',) * 8,
    ('level', 'spots', 'pars', 'hit', 'pulseDepth', 'strobeDepth', 'rate', 'fade'),
    ('red', 'green', 'blue', 'spots', 'pars', 'mrate', 'brate', 'crate'),
    ('play',) * 8,
    ('travel', 'mrate', 'phase', 'spread', 'slew', 'transition', 'zoom', 'edge'),
    ('depth', 'brate', 'beatPhase', 'attack', 'release', 'hit', 'pulseDepth', 'riseMs'),
    LOOPS, tuple('wall.'+k for k in WALL),
)
KNOBS = (ENCODERS, ENCODERS, FADERS[2], ENCODERS, FADERS[4], FADERS[5],
         LOOPS, tuple('wall.'+k for k in WALL_FINE))
LOOKS = ['Air','Vocal','Break','Build','Drop','Peak','Cinema','Techno','House','Fest','Min','Outro']
LABELS = (
    ['Gobo L','Pico L','Pico R','Gobo R','12x3W','18x1W','PARty','SuperFX'],
    ['Select','Spots','PARs','Accent','Pulse','Stb Dpt','FX Rate','ColFade'],
    ['Red','Green','Blue','Spots','PARs','Motion','Rhythm','Color'],
    [LOOKS[i] for i in slots],
    ['Size','Speed','Phase','Fan','Slew','Transit','Zoom','Edge'],
    ['Depth','Speed','Offset','Attack','Release','Accent','Pulse','Rise'],
    ['Energy','Size','Phase','Rate','Quant','Fade','Release','Pulse'],
    ['Wall','Speed','Detail','Scale','Rotate','Camera','Contr','Sync'],
)
COLORS = (
    [6]*4+[5]*4, [7,6,5,1,3,1,4,7], [1,2,4,6,5,4,3,7],
    [6,5,4,3,6,1,3,5], [5,5,5,6,6,6,7,7], [3,3,3,6,6,1,5,5],
    [1,5,5,3,3,6,6,7], [7,6,5,5,5,6,3,3],
)
RATE_NAMES = ['Link','1/4x','1/2x','1x','2x','4x','8x']
RANGES = {'spread':(-35,35), 'transition':(100,1800), 'riseMs':(0,200),
          'mrate':(0,6), 'brate':(0,6), 'crate':(0,6), 'rate':(0,5),
          'red':(0,255), 'green':(0,255), 'blue':(0,255)}
RANGES.update(loopRate=(0,4),loopQuant=(0,2),loopFade=(100,1600),loopRelease=(0,1600))
RANGES.update({'wall.'+k:wall.limits.get(k,(0,100)) for k in WALL+WALL_FINE})
HEADS = {'travel','phase','mrate','spread','slew','transition','zoom','edge',
         'motion','aim','mirror','reverse'}
GLOBAL = {'hit','pulseDepth','strobeDepth','riseMs','rate'}
RGB = ('red','green','blue')

def row(bank, note, state):
    """Use one map for the 16 button commands and their feedback."""
    j = note % 8
    if bank == 6:
        if note < 20: return 'loop',12*state['loopBank']+note-8
        return ('loopBank','loopMode','loopReverse','loopOff')[j-4],1
    if bank == 7:
        return ('wall.cue',j) if note < 16 else ('wall.'+WALL_KEYS[j],1)
    if note < 16:
        k = ('beat','motion','color','look','motion','beat')[bank]
    elif bank == 4:
        return (('motion',9),('motion',10),('motion',11),('motion',12),
                ('mirror',1),('reverse',1),('freeze',1),('motion',0))[j]
    elif bank == 5:
        return (('beat',9),('beat',0),('beatOrder',0),('beatOrder',1),
                ('beatOrder',2),('beatOrder',3),('brate',0),('endPulse',0))[j]
    else:
        k = ('motion','aim','pair','slot')[bank]
    return k, state['colors'][j] if k == 'color' else j + int(k in ('beat','motion'))

def matches(s, k, v):
    if k == 'loop': return v in s['loops']
    if k == 'loopOff': return any(s['mask']>>i&1 and (a>=0 or s['queued'][i]>=0) for i,a in enumerate(s['loops']))
    if k.startswith('loop'): return s[k] == v
    if k == 'freeze': return s['frozen']
    if k == 'endPulse': return bool(s['pulse'])
    if k == 'pair':
        pair = tuple(s['colors'][x] for x in cfg['pairs'][v])
    if k == 'color': k = s['side']
    for i, l in enumerate(s['lanes']):
        if not s['mask'] >> i & 1 or (i >= 4 and k in HEADS): continue
        if k == 'pair':
            if l['blend'] < 2 or (l['a'], l['b']) != pair: return False
        elif l.get(k) != v or (k == 'aim' and (l['xy'] is not None or l['spread'] != 0)): return False
    return bool(s['mask'] & (15 if k in HEADS else 255))

def display(k, x):
    if k == 'loopRate': return RATE_NAMES[x+1]
    if k == 'loopQuant': return ('Now','Beat','Bar')[x]
    if k in ('loopFade','loopRelease','wall.duration'): return str(x)+'m'
    if k == 'wall.rotation': return str(x)+'d'
    if k == 'wall.transition': return str(x)
    if k == 'rate': return RATE_NAMES[x+1]
    if k in ('mrate','brate','crate'): return RATE_NAMES[x]
    if k in ('riseMs','transition'): return str(x)+'m'
    if k == 'spread': return f'{round(x):+d}d'
    if k in RGB: return str(x)
    return str(round(x))+'%'

class Surface(legacy.XTouch):
    def __init__(self, qlc):
        super().__init__(qlc)
        self.m = qlc.mix
        self.m.touched = self.touched
        self.held = {}
        self.loop_keys = {}
        self.pressed = set()
        self.overlay = {}
        self.fine = False
        self.scrubTurn = False
        self.classic = False
        self.tempoPress = {}
        self.contact = {}
        self.next_display = 0
        self.settle = {}

    @staticmethod
    def port(device):
        # Exclude MIDIIN2/MIDIOUT2 (DIN), compact units and the extender.
        for i, name in enumerate(device.get_ports()):
            normalized = re.sub('[^a-z0-9]', '', name.lower())
            if re.fullmatch(r'\d*(?:midi(?:in|out)1?)?(?:behringer)?xtouch(?:usb)?\d*', normalized):
                return i, name

    def disconnect(self):
        for j, handle in self.held.values():
            if self.m.flash.get(('mcu',j)) is handle: self.m.act('flash', [j,0],source='mcu')
        for token in self.loop_keys.values():
            self.m.auto.release(token)
        self.loop_keys.clear()
        self.pressed.clear()
        self.overlay.clear()
        self.fine = False
        self.scrubTurn = False
        self.classic = False
        self.m.endGate()
        self.m.push.set()
        self.touched.clear()
        self.held.clear()
        self.tempoPress.clear()
        self.sent.clear()
        self.contact.clear()
        self.settle.clear()
        self.next_display = 0

    def read(self, k, i):
        """Return the physical target and the displayed value in native units."""
        s = self.m.s
        if k.startswith('wall.'): x = self.m.wall.c[k[5:]]
        elif k.startswith('loop'): x = s[k]
        elif k == 'strip': x = s['lanes'][i]['level']
        elif k == 'play': x = s['play'][i]
        elif k in GLOBAL: x = s[k]
        elif k in ('spots','pars'): x = s['trim'][int(k == 'pars')]
        else:
            ls = [s['lanes'][j] for j in self.m.selected() if j < 4 or k not in HEADS]
            if not ls: return None, '---'
            if k in RGB:
                values = [bytes.fromhex(l[s['side']])[i] for l in ls]
            else:
                values = [l.get(k, 0) for l in ls]
            x = values[0]
            if len(set(values)) > 1: return x, 'Mix'
        return x, display(k, x)

    def put(self, k, i, x):
        act = self.m.act
        if k.startswith('wall.'): act('wall',[k[5:],x])
        elif k in ('strip','play'): act(k,[i,x])
        elif k in RGB: act('rgb',[i,x])
        elif k in ('spots','pars'): act('trim',[int(k=='pars'),x])
        else: act(k,x)

    def target(self, i):
        # A selection or side change mid-gesture must never re-route an open fader.
        if i == 8: return ('gm',)
        s = self.m.s
        k = FADERS[s['bank']][i]
        independent = k.startswith(("loop","wall.")) or k in GLOBAL or k in ('strip','play','spots','pars')
        return (k,s['bank'],None if independent else s['mask'],s['side'] if k in RGB else None)

    def knobs(self,bank):
        return ENCODERS if self.classic else KNOBS[bank]

    def fader(self, i, position):
        if i not in self.touched: return  # Ignore device motor echoes.
        target, last, picked = self.contact[i]
        if target != self.target(i):
            self.contact[i] = (None,None,False)
            return
        k = target[0]
        lo, hi = RANGES.get(k,(0,100))
        x = round(lo+(hi-lo)*position)
        current = round(self.m.v[15]/2.55) if i == 8 else self.read(k,i)[0]
        if picked and last is not None and current != last:
            # An external edit won while touched. Require a new crossing.
            picked, last = False, None
        if not picked:
            if current is None: return
            goal = (current-lo)/(hi-lo)
            # If touched in transit, take over only at the commanded position.
            picked = abs(position-goal) <= min(.015,1/(hi-lo)) or (last is not None and (last-goal)*(position-goal)<=0)
            if not picked:
                self.contact[i] = (target,position,False)
                return
        # Add a small dead band to stepped controls near adjacent detents.
        if self.contact[i][2] and last is not None and hi-lo <= 6:
            if abs(lo+(hi-lo)*position-last)<.55: return
        if last == x and self.contact[i][2]: return
        self.contact[i] = (target,x,True)
        self.put(k,i,x)
        self.m.push.set()

    async def input(self, message):
        if len(message)!=3 or any(not isinstance(v,int) or not 0<=v<=127 for v in message[1:]): return
        status,n,x = message
        s = self.m.s
        b = s['bank']
        act = self.m.act
        if 224<=status<=232:
            self.fader(status-224,(n+128*x)/16383)
            return
        if status==176:
            d = (x&63)*(-1 if x&64 else 1)
            if not d: return
            if n==60:
                if 101 in self.pressed: self.scrubTurn = True
                if s['strobing'] or 101 in self.pressed:
                    act('strobeRate',round(s['hz']+.1*d,1))
                else: act('bpm',s['bpm']+d*(.1 if self.fine else 1))
            elif 16<=n<24:
                i = n-16
                k = self.knobs(b)[i]
                value,_ = self.read(k,i)
                if value is not None:
                    lo,hi = RANGES.get(k,(0,100))
                    step = 1 if self.fine else max(1,round((hi-lo)/128))
                    self.put(k,i,clamp(value+d*step,lo,hi))
                    self.overlay[i] = (b,time.monotonic()+1.1)
            self.m.push.set()
            return
        if status not in (128,144): return
        self.next_display = 0
        down = status==144 and x!=0
        if down:
            if n in self.pressed and n not in (80,82,83,93): return
            self.pressed.add(n)
        else:
            if n not in self.pressed and n in (79,101): return
            self.pressed.discard(n)
            if n in self.loop_keys:
                act('loopUp',self.loop_keys.pop(n))
        if n==79:
            # Use the same gesture and selection snapshot as the console footer.
            act('smartGate',['mcu',int(down)],source='mcu')
            self.m.push.set()
            return
        if n==101:
            if down: self.scrubTurn = False
            elif not self.scrubTurn: self.fine = not self.fine
            return
        if n in (74,89):
            if down:self.tempoPress[n]=(time.monotonic(),int(n==74 and not s['pulse']))
            else:self.tempoPress.pop(n,None)
        if TOUCH<=n<TOUCH+9:
            i = n-TOUCH
            if down:
                if i not in self.touched:
                    # On a settled fader, accept even a fast first gesture immediately.
                    motor = self.settle.get(i)
                    k = self.target(i)[0]
                    x = round(self.m.v[15]/2.55) if i == 8 else self.read(k,i)[0]
                    settled = x is not None and motor and motor[0] == self.target(i) and motor[1] == x and time.monotonic() > motor[2]
                    self.contact[i] = (self.target(i),x if settled else None,bool(settled))
                self.touched.add(i)
            else:
                self.touched.discard(i)
                self.contact.pop(i,None)
                self.sent.pop(('m',i),None)
            return
        if not down:
            if n in self.held:
                j,handle = self.held.pop(n)
                if self.m.flash.get(('mcu',j)) is handle: act('flash',[j,0],source='mcu')
            self.m.push.set()
            return
        if n in ASSIGN or n in (46,47):
            if not self.touched:
                act('bank',ASSIGN.get(n,clamp(b+(1 if n==47 else -1),0,len(FADERS)-1)))
        elif n==83: act('loopStop',0)
        elif n==102:
            self.classic = not self.classic
            self.overlay.clear()
        elif n==103: act('mute',0)
        elif n in (48,49): act('rate',s['rate']+(1 if n==49 else -1))
        elif n<8 or n==95:
            j = min(n,8)
            act('flash',[j,1],source='mcu')
            self.held[n] = (j,self.m.flash.get(('mcu',j)))
        elif n<24:
            k,v = row(b,n,s)
            if k == 'loop':
                token = 'mcu'+str(n)
                self.loop_keys[n] = token
                act(k,[v,token])
            elif k.startswith('wall.'):
                field = k[5:]
                if field in ('prev','next'): act('wall',[field,0])
                elif field == 'cue':
                    if not self.m.wall.c['hold'] and not self.m.wall.c['freeze']:
                        act('wall',['cue',v])
                        act('wall',['go',0])
                else: act('wall',[field,1-self.m.wall.c[field]])
            elif k in ('loopBank','loopMode','loopReverse'): act(k,1-s[k])
            elif k in ('reverse','mirror'): act(k,int(not matches(s,k,v)))
            else: act(k,v)
            if k=='pair': act('blend',2)
        elif n<32: act('select',n-24)
        elif n<40: act('group',n-32)
        elif 54<=n<62: act('color',s['colors'][n-54+8*int(b==2)])
        elif n in (62,63,64): act('group',n-54)
        elif n==65: act('side','a' if s['side']=='b' else 'b')
        elif n==66: act('blend',(s['lanes'][next(iter(self.m.selected()),0)]['blend']+1)%5)
        elif n==67: act('motion',9)
        elif n==68: act('beat',9)
        elif n==69: act('aim',8)
        elif 70<=n<=73: act('look',n-62)
        elif n in (75,76): act('shorten',1 if n==75 else -1)
        elif n==80: act('strobeOff',0)
        elif n==90: act('flash',[9,1])
        elif n in (84,85): act('show',61 if n==84 else 161)
        elif 96<=n<=99: act('nudge',[[0,1],[0,-1],[-1,0],[1,0]][n-96])
        elif n==100: act('spread',0);act('xy',[0,0])
        else:
            action = {50:'freeze',51:'darkMove',74:'pulseTap',77:'drop',78:'endPulse',
                      81:'undo',82:'strobeOff',86:'black',87:'sync',88:'clear',89:'tap',
                      91:'reset',92:'clear',93:'stop',94:'live'}.get(n)
            if action: act(action)
        self.m.push.set()

    def feedback(self, send):
        if not self.qlc.ready:
            self.sent.clear()
            self.settle.clear()
            self.next_display = 0
            return
        now = time.monotonic()
        for n,(start,newRoll) in list(self.tempoPress.items()):
            if now-start>=.6:
                self.tempoPress.pop(n,None)
                self.m.act('tempoHold',newRoll)
        if now < self.next_display: return
        self.next_display = now + .025
        s = self.m.state()
        b = s['bank']
        def emit(k,d):
            if self.sent.get(k)!=d:
                send(d)
                self.sent[k]=d
        def motor(i,percent,raw):
            if i in self.touched: return
            p = round(clamp(percent,0,1)*16383)
            if (self.target(i),raw) != self.settle.get(i,())[:2]:
                self.settle[i] = (self.target(i),raw,now+.35)
            emit(('m',i),[224+i,p&127,p>>7])

        lcd = []
        labels = LABELS[b].copy()
        if b==2: labels[:3] = [s['side'].upper()+' '+name for name in labels[:3]]
        for i,k in enumerate(FADERS[b]):
            x,word = self.read(k,i)
            if x is not None:
                lo,hi = RANGES.get(k,(0,100))
                motor(i,(x-lo)/(hi-lo),x)
            elif i not in self.touched:
                motor(i,0,None)
            if i in self.touched:
                target,last,picked = self.contact[i]
                if target != self.target(i): word='Lift'
                elif last is not None and not picked: word='Catch'
            elif self.overlay.get(i,(None,))[0] == b and now < self.overlay[i][1]:
                knob = self.knobs(b)[i]
                labels[i] = knob.split('.')[-1].title()
                word = self.read(knob,i)[1]
            lcd.append(f'{b+1} {word}')
        motor(8,s['gm']/100,s['gm'])
        for off,line in ((0,labels),(56,lcd)):
            data = ''.join(a[:7].ljust(7) for a in line).encode('ascii')
            emit(off,MCU_HEADER+[18,off]+list(data)+[247])
        emit('colors',MCU_HEADER+[114]+COLORS[b]+[247])

        # MCU timecode LEDs run right-to-left. Bank, clock (or strobe Hz), global rate.
        rate = ('0.25','0.50','1.00','2.00','4.00','8.00')[s['rate']]
        value = s['hz'] if s['strobing'] or 101 in self.pressed else s['bpm']
        digits = f'{b+1:02d} {value:5.1f}  {rate}'
        encoded = []
        for c in digits:
            if c=='.': encoded[-1] |= 64
            else: encoded.append(ord(c)&63)
        for j,c in enumerate(reversed(encoded)): emit(('d',j),[176,64+j,c])
        lamps = {46:b>0,47:b<len(FADERS)-1,48:s['rate']<2,49:s['rate']>2,50:s['frozen'],51:s['darkMove'],
                 62:s['mask']==85,63:s['mask']==170,65:s['side']=='b',67:matches(s,'motion',9),
                 68:matches(s,'beat',9),69:matches(s,'aim',8),74:bool(s['pulse']),
                 75:s['division']>0,76:s['division']<0,77:10 in s['held'],78:bool(s['pulse']),
                 79:s['strobing'],80:s['locked'],81:s['previous'],84:s['show']==61,
                 85:s['show']==161,86:s['black'],89:s['count']%1<.22,90:9 in s['held'],
                 93:not s['live'] and not s['show'],94:s['live'],95:8 in s['held']}
        lamps.update({32+j:s['mask']==sum(1<<i for i in masks[j]) for j in range(8)})
        lamps.update({64:False,66:any(s['lanes'][i]['blend']>=2 for i in self.m.selected()),
                      82:s['strobing'],83:any(x>=0 for x in s['loops']+s['queued']),101:self.fine or 101 in self.pressed})
        for note, bank in ASSIGN.items(): lamps[note]=bank==b
        for note in (87,88,91,92,96,97,98,99,100): lamps[note]=note in self.pressed
        for note in range(70,74): lamps[note]=s['look']==note-62
        for j,k in enumerate(self.knobs(b)):
            val,_ = self.read(k,j)
            lo,hi = RANGES.get(k,(0,100))
            ring = 0 if val is None else 0x20+round(11*clamp((val-lo)/(hi-lo),0,1))
            emit(('v',j),[176,48+j,ring])
            lamps[j] = True if j in s['held'] else 'blink' if s['mute']>>j&1 else False
            lamps[24+j] = bool(s['mask']>>j & 1)
            lamps[54+j] = matches(s,'color',s['colors'][j+8*int(b==2)])
            for note in (8+j,16+j):
                field,value = row(b,note,s)
                if field.startswith('wall.'):
                    c = self.m.wall.c
                    if field=='wall.cue':
                        w = self.m.wall
                        live = w.link['id'] if w.link else w.song[1] if w.song else c['live']
                        lamps[note] = 'blink' if w.pending==value else live==value
                    else: lamps[note] = bool(c.get(field[5:],0))
                elif field=='loop' and value in s['queued']: lamps[note]='blink'
                else: lamps[note]=matches(s,field,value)
        for n,on in lamps.items(): emit(('b',n),[144,n,1 if on=='blink' else 127 if on else 0])


