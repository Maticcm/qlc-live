"""Exercise authored bar arrivals at desk cadence without a DMX device."""
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'outputs/Live'))
from autoloops import BOOK, Loops, accent, phrase
from motion import Travel, wave
from mix import lane

def sample(bpm, multiplier):
    s=dict(bpm=bpm,darkMove=False)
    score=Loops(s)
    s['loopRate']=2+int(math.log2(multiplier))
    hz=bpm*multiplier/60
    frames=round(4/hz*40)
    dt=4/(frames*hz)
    worst=(0.,'')
    for k,(name,bars,*_) in enumerate(BOOK):
        for i in range(8):
            def hit(b):
                return accent(k,b,i,False,*phrase(k,b,i)[-2:])
            for b in (0.,.04,1.3,3.98):
                a,c=hit(b)
                z,d=hit(b+4*bars)
                assert abs(a-z)<1e-8 and c==d,(name,i,b)
            if i>=4:continue
            p=[0.,15.]
            v=[0.,0.]
            travel=Travel()
            base=lane(i)
            for j in range(1,bars*frames+1):
                score.clock=j*4/frames
                l,t,f=score.apply(i,base,(k,0,1),0)
                travel.step(l,i,t,f,p,v,j*dt,dt,True,False,False,False,(0,1,0))
                if j%frames==0:
                    worst=max(worst,(math.dist(wave(l,i,t,f),p),name))
    print(bpm,multiplier,round(worst[0],3),worst[1])
    return worst[0]

if __name__=='__main__':
    for args in [(90,1),(144,1),(155,1),(144,2),(144,4)]:
        assert sample(*args)<2
