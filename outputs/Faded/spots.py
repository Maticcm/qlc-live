"""Translate the eight-fixture Faded rehearsal to the Student VL3000 Spot."""
import re,csv,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(__file__).parent
xml=(out/'Faded.qxw').read_text()
def replace(f):
 j=int(re.search(r'<ID>(\d+)',f[0])[1])-101
 if j>3:return f[0]
 s=f[0].replace('Elation','Vari-Lite').replace('Platinum Wash ZFX Pro','VL3000 Spot').replace('Basic','Standard').replace('<Channels>20','<Channels>28')
 return re.sub('<Address>.*?</Address>',f'<Address>{160+32*j}</Address>',s)
xml=re.sub(r'<Fixture>.*?</Fixture>',replace,xml,flags=re.S).replace('FADED / AFTERIMAGE','FADED / SPOT').replace('FADED   RGB','FADED  SPOT')
def channels(vals):
 h=list(map(int,vals.split(',')))[1::2]
 tilt=round(32768+(256*h[2]+h[3]-32768)*265/270)
 r,g,b=h[4:7]
 spot=[h[9],h[0],h[1],tilt//256,tilt%256,128,24,0,255-r,255-b,255-g]+[0]*10+[255,0]
 return ','.join(f'{k},{z}' for k,z in enumerate(spot))
def step(m):
 items=m[2].split(':')
 for j in (1,3,5,7):items[j]=channels(items[j])
 return m[1].replace('Values="60"','Values="108"')+':'.join(items)
xml=re.sub('(<Step [^>]+>)([^<]+)',step,xml)
xml=re.sub('(<FixtureVal ID="10[1-4]">)([^<]+)',lambda m:m[1]+channels(m[2]),xml)
doc=ET.fromstring(xml)
assert len(doc.findall('.//{*}Step'))==5311
(out/'Faded Spot.qxw').write_text(xml)
rows=list(csv.reader((out/'RGB patch.csv').open()))
for j,row in enumerate(rows[1:5]):row[3:5]=['Vari-Lite VL3000 Spot Enhanced 16-bit',28];row[7:9]=[161+j*32,188+j*32]
with (out/'Spot patch.csv').open('w',newline='') as f:csv.writer(f).writerows(rows)

