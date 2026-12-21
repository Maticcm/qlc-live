"""Isolated spectrum and tempo worker. Defaults to Windows loopback."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).with_name('audio_lib')))
import numpy as np
import pyaudiowpatch as pa

def detect(samples,rate):
    # 5 ms frames, bass attack and broadband spectral flux.
    hop=round(rate*.005)
    win=hop*6
    frames=np.lib.stride_tricks.sliding_window_view(samples,win)[::hop]
    if len(frames)<740 or np.max(np.abs(samples[-rate:]))<.00015:return None
    spec=np.abs(np.fft.rfft(frames*np.hanning(win).astype('f'),axis=1)[:,:160])
    log=np.log1p(spec/(np.mean(spec)+1e-8))
    flux=np.maximum(log[2:]-log[:-2],0)
    def norm(x):
        return np.minimum(x/(x.std()+1e-6),6)
    y=.6*norm(flux[:,:5].sum(1))+.4*norm(flux[:,5:].sum(1))
    y-=np.mean(y)
    if np.std(y)<.13:return None
    ac=np.correlate(y,y,'full')[len(y)-1:]
    ac=ac/(ac[0]+1e-8)
    bpm=np.arange(70,206,.1)
    lag=60*rate/hop/bpm
    # Prefer strong periodicity spanning multiple beats over isolated fills.
    score=sum(w*np.interp(lag*n,np.arange(len(ac)),ac,right=0) for n,w in enumerate((1,.78,.62,.48),1))
    score*=np.interp(bpm,[70,91,110,165,190,206],[.65,.85,1,1,.91,.84])
    i=score.argmax()
    if score[i]<.39:return None
    return round(float(bpm[i]),1),round(float(score[i]),2)

import json
from analysis_wall import Meter
def watch():
    idx,pair,N,db,auto=map(int,sys.argv[1:6] or [-1,0,2048,0,1])
    with pa.PyAudio() as audio:
        api=audio.get_host_api_info_by_type(pa.paWASAPI)['index']
        choices={d['index']:d for d in (audio.get_device_info_by_index(i) for i in range(audio.get_device_count())) if d['hostApi']==api and d['maxInputChannels']>0}
        print('devices',json.dumps([[i,d['name'],d['maxInputChannels']] for i,d in choices.items()]),flush=True)
        if idx<0:d=audio.get_default_wasapi_loopback()
        else:
            name=sys.argv[6] if len(sys.argv)>6 else ''
            d=choices.get(idx)
            if not d or d['name']!=name:d=next(item for item in choices.values() if item['name']==name)
        rate=int(d['defaultSampleRate']);ch=d['maxInputChannels'];l=min(pair,ch-1);r=min(l+1,ch-1)
        meter=Meter(rate,N);gain=10**(db/20)
        stream=audio.open(format=pa.paFloat32,channels=ch,rate=rate,input=True,input_device_index=d['index'],frames_per_buffer=512)
        print('device',d['name'],flush=True)
        buf=np.empty(0,'f');last=time.perf_counter();due=last;recent=[];bpm=quality=0
        try:
            while True:
                time.sleep(.017)
                now=time.perf_counter()
                n=stream.get_read_available()
                if n>0:
                    part=np.frombuffer(stream.read(n,exception_on_overflow=False),'f').reshape(-1,ch)[:,[l,r]]
                    buf=np.concatenate((buf,part.mean(1)*gain))[-rate*9:]
                    data=meter.read(part,now,gain,auto,bpm,quality)
                    print('analysis',json.dumps(data,separators=(',',':')),flush=True)
                    last=now
                if now<due:continue
                due=now+.55
                if now-last>1.3 or (len(buf)>rate and np.max(np.abs(buf[-rate:]))<.00015):
                    buf=np.empty(0,'f');recent.clear();bpm=quality=0
                    print('idle',flush=True)
                    continue
                # Do not vote repeatedly on a frozen WASAPI buffer after playback stops.
                if now-last>.18 or np.max(np.abs(buf[-int(.45*rate):]),initial=0)<.00015:
                    recent.clear()
                    continue
                hit=detect(buf,rate) if len(buf)>=rate*4 else None
                if not hit:
                    recent.clear();quality=0;print('listening',flush=True);continue
                candidate,score=hit
                if recent and abs(candidate-recent[-1])>=1.5:recent.clear()
                recent=(recent+[candidate])[-5:]
                # Lock quickly on new playback. Require sustained evidence to
                # replace a valid clock during a breakdown or an audio tail.
                votes=5 if bpm and abs(candidate-bpm)>max(3,bpm*.04) else 2
                if len(recent)>=votes and max(recent)-min(recent)<1.5:
                    bpm=round(float(np.median(recent)),1)
                    quality=min(.99,score/2.35)
                    print('tempo',bpm,quality,flush=True)
                else:print('listening',flush=True)
        finally:stream.close()

if __name__=='__main__':watch()
