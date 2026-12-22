"""Re-score only the two stock 25 fps sequences. Keep local routing, audio and edits."""
from hashlib import sha256
from math import cos, exp, pi, sin
from pathlib import Path
import re
import sys

# Original QLC+ sequence bodies, excluding indentation and line endings.
original = ('ff73201b299c9c830397dd8eb7cfb65af540956bb6b864ee7b1d4b7d622bf8be',
            '5e8b07550a1745a7e02698daf6e3261b2ea474baa739f0e16c943c6fe275e709')
# Shared lead attacks measured separately on the two returns of Faded.
lead = [
    (54.7686, 0), (55.1128, 0), (55.7863, 1), (56.4547, 1), (57.1232, 0), (57.4525, 0),
    (57.7817, 0), (58.4552, 1), (59.1237, 1), (59.4529, 0), (59.8171, 0), (60.1164, 0),
    (60.4656, 0), (61.1191, 1), (61.7876, 1), (62.1169, 0), (62.496, 0), (62.7854, 0),
    (63.1246, 0), (63.838, 1), (64.4566, 1), (64.7858, 0), (65.13, 0), (65.4493, 0),
    (65.7835, 0), (66.457, 1), (67.1055, 1), (67.4498, 0), (67.789, 0), (68.1182, 0),
    (68.4525, 0), (69.121, 1), (69.7894, 1), (70.4579, 0), (70.7722, 0), (71.1414, 0),
    (71.4557, 0), (71.8198, 1), (72.1191, 0), (72.4883, 1), (73.1219, 0), (73.4561, 0),
    (73.7504, 0), (74.4489, 1), (74.803, 0), (75.0874, 1), (75.4316, 0), (75.7858, 0),
    (76.1201, 0), (76.4493, 0), (77.1477, 1), (77.7913, 1), (78.4597, 0), (79.1282, 0),
    (79.8017, 1), (80.121, 0), (80.4502, 1), (80.8144, 0), (81.1187, 0), (81.4529, 0),
    (81.7971, 0), (82.4557, 1), (83.1191, 1), (83.8176, 0), (84.1718, 0), (84.4511, 0),
    (85.1196, 1), (85.4538, 0), (85.7981, 1), (86.0924, 0), (86.4416, 0), (86.7858, 0),
    (87.125, 0), (87.7885, 1), (88.457, 1), (89.1155, 0), (89.789, 0), (90.4525, 1),
    (90.7867, 0), (91.121, 1), (91.4552, 0), (91.7795, 0), (92.1187, 0), (92.4829, 0),
    (93.1563, 1), (93.7899, 1), (94.4933, 0), (94.8126, 0), (95.1019, 0), (95.7854, 1),
    (96.1196, 0), (96.4289, 1), (96.7881, 0), (97.1423, 0), (152.1024, 1), (152.4466, 1),
    (153.13, 0), (153.7885, 0), (154.462, 1), (154.7863, 1), (155.1155, 1), (155.784, 0),
    (156.4924, 0), (156.7867, 1), (157.1459, 1), (157.4502, 1), (157.7944, 1), (158.4529, 0),
    (159.1563, 0), (159.4507, 1), (159.8248, 1), (160.1191, 1), (160.4484, 1), (161.1718, 0),
    (161.7854, 0), (162.1196, 1), (162.4638, 1), (162.7831, 1), (163.1173, 1), (163.7808, 0),
    (164.4393, 0), (164.7835, 1), (165.1228, 1), (165.457, 1), (165.8212, 1), (166.4996, 0),
    (167.1182, 0), (167.7917, 1), (168.106, 1), (168.4801, 1), (168.7894, 1), (169.1586, 0),
    (169.4529, 1), (169.7922, 0), (170.4906, 1), (170.7899, 1), (171.1241, 1), (171.7776, 0),
    (172.1318, 1), (172.4212, 0), (172.7604, 1), (173.1196, 1), (173.4538, 1), (173.7931, 1),
    (174.4516, 0), (175.1201, 0), (175.7885, 1), (176.452, 1), (177.1355, 0), (177.4547, 1),
    (177.8389, 0), (178.1482, 1), (178.4575, 1), (178.7867, 1), (179.1259, 1), (179.7845, 0),
    (180.4529, 0), (181.1314, 1), (181.5055, 1), (181.7799, 1), (182.4484, 0), (182.7876, 1),
    (183.1418, 0), (183.4262, 1), (183.7754, 1), (184.1196, 1), (184.4538, 1), (185.1223, 0),
    (185.7858, 0), (186.4543, 1), (187.1278, 1), (187.7913, 0), (188.1205, 1), (188.4547, 0),
    (188.789, 1), (189.0883, 1), (189.4525, 1), (189.8017, 1), (190.4851, 0), (191.0937, 0),
    (191.8371, 1), (192.1464, 1), (192.4756, 1), (193.1191, 0), (193.4534, 1), (193.7627, 0),
    (194.1219, 1), (194.4761, 1),
]
# WINSON vocal entries and the two pairs of pickup knocks.
voice = [
    (0.49, 1), (2.14, 1), (3.75, 0), (5.21, 0), (6.78, 1), (8.11, 1),
    (11.64, 0), (12.24, 1), (12.6, 0), (13.2, 1), (13.76, 0), (14.17, 1),
    (14.93, 0), (15.32, 1), (15.72, 0), (16.3, 1), (16.87, 0), (17.3, 1),
    (17.86, 0), (18.23, 1), (18.79, 0), (19.59, 0), (19.78, 1), (20.34, 0),
    (20.8, 1), (21.14, 0), (21.51, 1), (64.48, 0), (64.68, 1), (90.376, 0),
    (91.876, 0), (93.606, 1), (95.056, 1), (96.596, 0), (98.136, 0), (101.446, 0),
    (102.046, 0), (102.406, 1), (103.006, 0), (103.566, 1), (103.976, 0), (104.736, 1),
    (105.126, 0), (105.526, 1), (106.106, 0), (106.676, 1), (107.106, 0), (107.666, 1),
    (108.036, 0), (108.596, 1), (109.396, 0), (109.586, 1), (110.146, 0), (110.606, 0),
    (110.946, 1), (111.316, 0), (163.5, 1), (163.94, 0),
]
sequence = re.compile(rb'<Function ID="(\d+)" Type="Sequence"[^>]+>(.*?)</Function>',re.S)
step = re.compile(rb'(<Step [^>]+>)([^<]+)(</Step>)')

def ease(x):
    return .5-.5*cos(pi*min(1,max(0,x)))

def window(t,start,end,ramp):
    return ease((t-start)/ramp)*ease((end-t)/ramp)

rests = ([(10.42, 10.76), (52.17, 53.75), (54.54, 54.8), (74.94, 75.38), (97.25, 97.72), (150.88, 151.12), (151.81, 152.126), (172.22, 172.64), (194.61, 194.9)],
         [(22.18, 23.93), (60.16, 60.47), (64.82, 65.056), (77.21, 77.44), (86.72, 87.05), (88.68, 90.34), (111.986, 113.736), (139.39, 139.92), (161.06, 161.37), (163.04, 163.48), (164.02, 164.153), (176.3, 176.53), (186.78, 187.0), (188.82, 188.95)])

def veil(t,winson):
    # The spot conversion left a non-zero bed under the written rests.
    edge=ease(t/.18)*(1-ease((t-(191.4 if winson else 202.4))/(3.55 if winson else 6.)))
    for a,b in rests[winson]:
        if a-.115<=t<b:
            return edge*(1-ease((t-a+.115)/.115))
    return edge

def shape(path,limit):
    # Symmetric offline pass. Redistribute tight turns into neighbouring frames
    # without moving the whole path later or eroding long, straight strokes.
    p=[path[0]]+[(a+6*b+c)/8 for a,b,c in zip(path,path[1:],path[2:])]+[path[-1]]
    for _ in range(120):
        changes=[]
        for j in range(1,len(p)-1):
            d=p[j-1]+p[j+1]-2*p[j]
            if abs(d)>limit:
                changes.append((j,.38*(d-(limit if d>0 else -limit))))
        for j,delta in changes:p[j]+=delta
        if not changes or max(abs(v) for _,v in changes)<.00025:break
    return p

def score(rows,winson):
    # Pairs in workspace order: outside L/R, then inside L/R. PAR order is inverted.
    paths=[[] for _ in range(8)]
    punches=[[0.]*len(rows) for _ in range(2)]
    for event in (voice if winson else lead):
        t,pair=event
        for n in range(max(0,round(t*25)-2),min(len(rows),round(t*25)+11)):
            dt=n*.04-t
            punches[pair][n]=max(punches[pair][n],exp(-.5*(dt/(.042 if dt<0 else .123))**2))
    for n,row in enumerate(rows):
        t=n*.04
        down=65.0563 if t<100 else 164.153
        pulse=(t-down)*155/60
        drop=window(pulse,-.6,56 if t<100 else 64,.55) if winson else 0
        # The vocal opens a fan over four bars. Tighten the gap on each roll,
        # then let the final narrow silhouette fall away before the first kick.
        lift=fan=0
        if winson:
            u=(t-(24.798 if t<90 else 114.60))*155/60
            fan=window(u,-.5,64,3)*(.5-.5*cos(pi*u/8))
            build=(t-(49.57 if t<90 else 151.76))*155/60
            lift=window(build,-1,27 if t<90 else 24,1.8)*ease((build+1)/22)
        else:
            u=(t-(32.126 if t<105 else 118.793))*1.5
            fan=window(u,-1,16 if t<105 else 32,2)*(.5-.5*cos(pi*u/8))
            lift=window(t,42.4,52.3,.8)*ease((t-42)/10)+window(t,139.8,150.9,1)*ease((t-140)/10)
        gate=veil(t,winson)
        for j,values in enumerate(row):
            a=values
            pair=(j//2)%2 if j<4 else 1-(j-4)//2
            role=1 if pair==0 else -1
            if j<4:
                pan=(a[3]*256+a[5])*540/65536-180
                el=45-(a[7]*256+a[9])*270/65536
                side=1 if j%2 else -1
                pan+=side*((5 if not pair else -2.6)*fan-(3.5 if not pair else 1.6)*lift)
                el+=(2 if pair else .7)*fan+(7 if pair else 4)*lift
                if winson:
                    # An eight-count call across the pairs, answered by the floor.
                    el+=drop*(1.9+1.9*role*cos(pi*pulse/4))
                else:
                    # Keep melody in separate axes. Widen the fan on the return.
                    for start,lateral in ((54.793,0),(152.126,1)):
                        weight=window(t,start-.45,start+42.55,.45)
                        if pair==lateral:pan*=1+weight*(.28 if lateral else .19)
                        else:el+=weight*.19*max(0,el-15)
                paths[2*j].append(pan)
                paths[2*j+1].append(el)
            # Carve space around existing hits. Never illuminate a written zero.
            accent=punches[pair][n]
            if drop:
                answer=cos(pi*pulse/2)*role*(1 if j<4 else -1)
                accent=max(accent,drop*exp(-6*(1-cos(2*pi*pulse)))*(.66+.34*answer))
            gain=1+.14*accent-.08*punches[1-pair][n]-.076*drop
            if j>=4:gain=1+.105*punches[1-pair][n]-.075*accent
            a[1]=min(255,round(a[1]*gain*gate))
    for axis,path in enumerate(paths):
        for row,v in zip(rows,shape(path,(355 if axis%2==0 else 285)/625)):
            enc=round(65536*((45-v)/270 if axis%2 else (180+v)/540))
            a=row[axis//2]
            k=7 if axis%2 else 3
            a[k],a[k+2]=divmod(enc,256)

def migrate(src,dest):
    data=Path(src).read_bytes()
    changed=False
    for song,signature in enumerate(original):
        blocks=[m[2] for m in sequence.finditer(data) if int(m[1])//100==song]
        if sha256(re.sub(rb'\s+',b'',b''.join(blocks))).hexdigest()!=signature:
            print(('WINSON' if song else 'Faded')+' already updated or edited. Preserved.')
            continue
        rows=[[[int(v) for v in group.split(b',')] for group in m[2].split(b':')[1::2]]
              for block in blocks for m in step.finditer(block)]
        score(rows,song)
        frames=iter(rows)
        def emit(m):
            fields=m[2].split(b':')
            fields[1::2]=[','.join(map(str,v)).encode() for v in next(frames)]
            return m[1]+b':'.join(fields)+m[3]
        data=sequence.sub(lambda m:step.sub(emit,m[0]) if int(m[1])//100==song else m[0],data)
        changed=True
        print('Updated',len(rows),'frames')
    if changed:Path(dest).write_bytes(data)

if __name__=='__main__':
    migrate(*sys.argv[1:])
