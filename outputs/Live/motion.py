"""Stage geometry in metres and degrees. Quantization happens at the output only."""
from math import atan2, cos, sin, sqrt, degrees, tau, hypot, ceil
from engine import clamp

# Capture Spot import.csv: zero mounting rotations, stage centre at X=0.
X=(-2.52,-.64,.64,2.52)
Z=3.17
ORDERS=((0,1,2,3),(3,2,1,0),(2,0,1,3),(0,2,3,1))
def aim_at(i,x,forward,height):
    return degrees(atan2(x-X[i],forward)),degrees(atan2(height-Z,hypot(x-X[i],forward)))

def formation(i,k):
    # On the Capture mount DMX pan one-third faces the room.
    x=X[i]
    if k==1:return aim_at(i,(-6.9,-2.05,2.05,6.9)[i],12,6.3)
    if k==2:return aim_at(i,(-3.7,-1.15,1.15,3.7)[i],15,6.7)
    if k==3:return aim_at(i,(3.75,1.35,-1.35,-3.75)[i],13,6.7 if abs(x)>1 else 5.3)
    if k==4:return aim_at(i,0,11,6.4)
    if k==9:return ((22,-12,12,-22)[i],(10,18,18,10)[i])
    if k==10:return (0,0)
    if k==8:return aim_at(i,x+(-3.2,1.1,-1.1,3.2)[i],12,5.1+1.4*i)
    return (0 if k<6 else -21 if k==6 else 21,35 if k==5 else 15)

POSES=tuple(tuple(formation(i,k) for i in range(4)) for k in range(11))
def center(l,i):
    return l['xy'] if l['xy'] is not None else POSES[l['aim']][i]

def wave(l,i,beat,hz):
    """Four musical steps per stroke cycle. Keep the visual accent on the turn."""
    k=l['motion'];side=-1 if i<2 else 1
    yaw,el=center(l,i)
    yaw+=(-1,-1/3,1/3,1)[i]*l['spread']
    if k==0 or not l['travel']:return yaw,el
    if k==11 and l['building']:
        # Build draws the shafts together over eight beats, then holds the pinch.
        u=clamp(beat/8,0,1)
        yaw+=(POSES[4][i][0]-yaw)*u*u*(3-2*u)
        el+=3*u
    rank=ORDERS[l['order']][i]
    mirror=l['mirror']
    if mirror:
        # A physical pair shares a phase, including centre and edge orderings.
        rank=min(i,3-i) if l['order'] in (0,3) else 1-min(i,3-i)
    offset=l['phase']/100-(0 if k in (5,6,11) else .25)
    a=tau*(beat*(-1 if l['reverse'] else 1)/4-offset*rank)
    sn,cs=sin(a),cos(a)
    outer=abs(X[i])>1
    signed=side if mirror else 1
    # Amplitudes in degrees. Second harmonics carry less travel.
    if k==1:dx,dy=side*20*cs,0
    elif k==2:dx,dy=side*(15 if outer else -12)*cs,0
    elif k==3:dx,dy=signed*11*sn,11*cs
    elif k==4:dx,dy=signed*17*sn,5*sin(2*a)
    elif k==5:dx,dy=0,13*cs
    elif k==6:dx,dy=signed*14*sn,0
    elif k==7:
        # The two petals part together. Outer shafts stay low while the core lifts.
        dx,dy=side*(18 if outer else 6)*cs,-6*cs if outer else 5+10*cs
    elif k==8:dx,dy=-side*(22 if outer else 13)*cs,(4 if outer else -4)*cs
    elif k==9:dx,dy=0,-(11 if outer else 8)*cs+(0 if outer else 4)
    elif k==10:dx,dy=signed*21*cs,0
    elif k==11:
        # A rounded crest passes down the row, leaving a long, low return.
        dx,dy=0,22*((.5+.5*cs)**3-.3125)
    else:dx,dy=signed*22*sn,6*cs
    w=tau*hz/4
    # Constrain the throw before asking the axis to follow an impossible path.
    horizontal=(0,20,15,11,17,0,14,18,22,0,21,0,22)[k]
    vertical=(0,0,0,11,10,13,0,10,4,11,0,21,6)[k]
    scale=l['travel']*.01
    if horizontal:scale*=min(1,(18+.87*l['slew'])/(horizontal*w),345/(horizontal*w*w))
    if vertical:
        curve=20 if k==4 else 33 if k==11 else vertical
        scale=min(scale,l['travel']*.01*min(1,(13+.68*l['slew'])/(vertical*w),280/(curve*w*w)))
    # Compress only the outward stroke near a rail. Retain the full return.
    def stroke(centre,offset,lo,hi):
        centre=clamp(centre,lo,hi)
        space=(hi-centre if offset>0 else centre-lo)
        if abs(offset)<=space*.76:return centre+offset
        width=.24*space
        return centre+(1 if offset>0 else -1)*(space-width*width/(abs(offset)-space*.76+width))
    return stroke(yaw,scale*dx,-65,65),stroke(el,scale*dy,-68,43)

def follow(p,v,goal,feed,dt,vmax,acc,lo,hi):
    # Match the velocity of the reference path. Braking against each isolated
    # sample creates a visible hitch at every reversal.
    d=goal-p
    half=acc*dt*.5
    correction=min(abs(d)*20,sqrt(half*half+1.55*acc*abs(d))-half)
    desired=feed+(correction if d>0 else -correction)
    # Reserve room for braking even if the XY cursor or the target stops.
    upper=sqrt(half*half+2*acc*max(0,hi-p-v*dt*.5))-half
    lower=sqrt(half*half+2*acc*max(0,p-lo+v*dt*.5))-half
    desired=clamp(desired,-min(vmax,lower),min(vmax,upper))
    nxt=v+clamp(desired-v,-2*half,2*half)
    return p+(v+nxt)*dt*.5,nxt

class Travel:
    def __init__(self):
        self.key=None
        self.last=None
        self.fade=1.
        self.dark=0.
        self.fast=0.
        self.frozen=None
        self.elapsed=0.
    def step(self,l,i,beat,hz,p,v,now,dt,preview,freeze,dark,fast,epoch):
        if fast:self.fast=now+.10
        direct=now<self.fast and not dark
        if not freeze:self.frozen=None
        elif self.frozen is None:
            self.frozen=[a+b*abs(b)/(2*acc) for a,b,acc in zip(p,v,(430,350))]
        target=self.frozen or wave(l,i,beat,hz)
        if not freeze and 'arrival' in l:
            future,b,f,w=l['arrival']
            landing=wave(future,i,b,f)
            target=[x+(y-x)*w for x,y in zip(target,landing)]
        bounds=((-65,65),(-68 if preview else 11,43))
        goal=[clamp(a,*bound) for a,bound in zip(target,bounds)]
        key=(l['motion'],l['aim'],tuple(l['xy'] or ()),l['spread'],l['phase'],l['order'],
             l['mirror'],l['reverse'],l['travel'],freeze,epoch)
        # Authored bar changes already have a lead-in. Only an operator
        # handoff (including a manual pin) should restart the transition.
        if 'gesture' in l:key=(l['gesture'],freeze,epoch)
        if key!=self.key:
            self.key=key
            if dark:
                self.dark=now+.095
                self.fade=0.
            self.origin=p.copy();self.v0=v.copy()
            self.elapsed=0.
            self.duration=(.075 if direct else l['transition']*.001)
            if not direct and not freeze:
                # A cross-stage reset may need longer than the requested blend.
                for ax in range(2):
                    distance=abs(goal[ax]-p[ax])
                    vmax=(19+.91*l['slew'],14+.72*l['slew'])[ax]
                    self.duration=max(self.duration,1.58*distance/vmax,sqrt(6*distance/(430,350)[ax]))
            self.last=p.copy()
        if not dark:self.dark=0.
        if self.dark>now:
            self.origin=p.copy();self.v0=[0.,0.]
            goal=p.copy()
        else:
            self.elapsed+=dt
            u=min(1.,self.elapsed/self.duration) if self.duration else 1.
            if u<1 and not freeze:
                # A continuous handoff to a moving destination, including the
                # outgoing velocity. Repeated XY drags track the latest point.
                if direct:w=1
                elif l['easing']==1:w=u**3*(10+u*(6*u-15))
                elif l['easing']==2:w=1-(1-u)**3
                else:w=u*u*(3-2*u)
                coast=self.elapsed*(1-u)**2
                goal=[(a+b*coast)*(1-w)+z*w for a,b,z in zip(self.origin,self.v0,goal)]
        count=max(1,ceil(dt/.006));h=dt/count
        if h>0:
            for ax,(lo,hi) in enumerate(bounds):
                speed=(106,80)[ax] if direct else (19+.91*l['slew'],14+.72*l['slew'])[ax]
                acc=(430,350)[ax]
                old=self.last[ax];d=(goal[ax]-old)/count
                pos,vel=p[ax],v[ax]
                feed=clamp(d/h,-speed,speed) if not direct else 0.
                for n in range(1,count+1):
                    pos,vel=follow(pos,vel,clamp(old+d*(n-.5),lo,hi),feed,h,speed,acc,lo,hi)
                p[ax]=clamp(pos,lo,hi);v[ax]=vel if lo<=pos<=hi else 0
        self.last=goal
        if self.dark and now>=self.dark and self.elapsed>=self.duration:
            if max(abs(x-y) for x,y in zip(goal,p))<.55 and (l['motion'] or max(map(abs,v))<3):
                self.dark=0.
        if not self.dark:self.fade=min(1,self.fade+dt/.135)
        return bool(self.dark)

