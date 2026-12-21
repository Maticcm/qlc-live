import json,uuid,zipfile,shutil
from pathlib import Path
out=Path('../../outputs/Stream Deck XL')
out.mkdir(parents=True,exist_ok=True)
uid='local.qlc.livexl'
d=Path(uid+'.sdPlugin')
name='QLC Live XL'
m=json.loads((d/'manifest.json').read_text(encoding='utf-8-sig'))
m.update(Version='1.4.0.0',CategoryIcon='images/category')
m['Actions'][0]['States']=[dict(Image='images/offline',TitleAlignment='top',FontSize=17,TitleColor='#ffbe58',FontStyle='Bold')]
m['Description']='Live control and feedback for the QLC+ eight-fixture virtual console.'
(d/'manifest.json').write_text(json.dumps(m,indent=2))
def guid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,uid+'/'+str(n))).upper()
root=guid('root')+'.sdProfile/'
ids=[guid('page'+str(i)) for i in range(10)]
keys=json.loads((d/'keys.json').read_text())
profile=d/(name+'.streamDeckProfile')
with zipfile.ZipFile(profile,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr(root+'manifest.json',json.dumps(dict(Device=dict(Model='20GAT9901',UUID=''),Name=name,Pages=dict(Current=ids[0],Default=ids[0],Pages=ids),Version='3.0')))
 for i,page in enumerate(ids):
  dest=root+'Profiles/'+page+'/'
  actions={}
  for j in range(32):
   n=32*i+j;a=keys[n];nav=j<7
   pic='Images/'+guid(n)+'.png'
   z.write(d/f"images/{n}-{int(i==j and nav)}.png",dest+pic)
   state={'ShowTitle':False}
   if nav:state['Image']=pic
   if a['k']=='tap':state.update(ShowTitle=True,TitleAlignment='top',FontSize=17,FontStyle='Bold',TitleColor='#ffbe58')
   actions[f'{j%8},{j//8}']=dict(ActionID=guid(n),LinkedTitle=True,Name='Go to Page' if nav else 'Live key',Plugin=dict(Name='Pages',UUID='com.elgato.streamdeck.page',Version='1.0') if nav else dict(Name=name,UUID=uid,Version=m['Version']),Resources=None,Settings=dict(PageIndex=j+1) if nav else dict(key=n,layout=13),State=0,States=[state],UUID='com.elgato.streamdeck.page.goto' if nav else uid+'.key')
  z.writestr(dest+'manifest.json',json.dumps(dict(Controllers=[dict(Type='Keypad',Actions=actions)])))
with zipfile.ZipFile(profile) as z:
 assert not z.testzip()
 for i,p in enumerate(ids):
  actions=json.loads(z.read(root+'Profiles/'+p+'/manifest.json'))['Controllers'][0]['Actions']
  assert len(actions)==32
  for j,a in enumerate(actions.values()):
   assert a['Settings']==({'PageIndex':j+1} if j<7 else {'key':i*32+j,'layout':13})
   if j<7:assert root+'Profiles/'+p+'/'+a['States'][0]['Image'] in z.namelist()
shutil.copy2(profile,out/profile.name)
for page in (7,8,9,10):
 assert keys[page*32+8]['k']=='page' and keys[page*32+8]['x']==0
for page in range(11):
 assert [keys[page*32+j]['k'] for j in (7,24,25,31)]==['black','stop','live','tap']
assert sorted(a['x'] for a in keys[288:] if a['k']=='loop')==list(range(24))
print('Verified 320 keys and 32 bank B states')


with zipfile.ZipFile(out/(uid+'.streamDeckPlugin'),'w',zipfile.ZIP_DEFLATED) as z:
 for item in sorted(d.rglob('*')):
  if item.is_file() and item.suffix in ('.json','.png','.txt','.mjs','.cjs','.streamDeckProfile'):
   z.write(item,item.as_posix())
