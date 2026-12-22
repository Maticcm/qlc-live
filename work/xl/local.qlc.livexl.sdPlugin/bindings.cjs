// Both the packager and plugin use this mapping. Every decision is made from the console snapshot.
const masks=[255,15,112,6,9,51,76,0,85,170]
const spots=new Set(['motion','aim','zone','size','toggle'])
const needTarget=new Set(['color','pair','cycle','motion','aim','zone','size','toggle','beat','clear','flash','mute','pulseTap','look'])
function targets(s,a){
 const onlySpots=spots.has(a.k)||a.field==='mrate'||a.x==='mrate'
 return s.lanes.filter((_,i)=>(s.mask>>i&1)&&(!onlySpots||i<4))
}
function remaining(value,dir){
 return Math.max(0,Math.min(10,dir>0?Math.floor(value/10)+1:Math.ceil(value/10)-1))
}
function status(s,a){
 const {k,x}=a,L=targets(s,a),all=f=>L.length>0&&L.every(f)
 if(s.show&&['pulseTap','drop','flash','shorten','endPulse','look'].includes(k))return 'dim'
 if(k==='motion'&&x>=10&&!('transition' in s.lanes[0]))return 'dim'
 if(!L.length&&(needTarget.has(k)||(k==='speed'&&x!=='rate')||(k==='step'&&a.field!=='rate')))return 'dim'
 switch(k){
 case 'strobeOff':return s.strobing?1:'dim'
 case 'follow':return s.qlcBpm?+s.follow:'dim'
 case 'loop':return s.show||!s.live||!s.mask?'dim':s.queued.includes(x)?'pending':+s.loops.includes(x)
 case 'loopBank':return 1
 case 'loopMode':return s.loopMode
 case 'loopRate':return 2+s.loopRate
 case 'energy':return ({55:'low',75:'mid',100:'high'})[s.loopEnergy]||(s.loopEnergy===90?0:'custom')
 case 'page':return +(s.page===x)
 case 'rate':return +(s.rate===x)
 case 'black':case 'darkMove':return +s[k]
 case 'live':return s.show===61?'faded':s.show===161?'winson':s.live?'gm'+Math.ceil(s.gm/10):0
 case 'stop':return +(!s.live&&!s.show)
 case 'stopShow':return s.show?0:'dim'
 case 'show':return s.mediaErrors?.[x]?'dim':+(s.show===x)
 case 'freeze':return +s.frozen
 case 'undo':return s.previous?0:'dim'
 case 'select':return (s.mask>>x&1)+2*(s.mute>>x&1)
 case 'group':return +(masks[x]===s.mask)
 case 'mute':return (s.mask&s.mute)===s.mask?1:s.mask&s.mute?'mixed':0
 case 'color':return +all(l=>l.blend===0?l.a===x:l.blend===1&&l.b===x)
 case 'pair':return +all(l=>l.a===a.pair[0]&&l.b===a.pair[1]&&l.blend>=2)
 case 'cycle':return all(l=>l.blend===L[0].blend)?2+L[0].blend:'mixed'
 case 'toggle':return +all(l=>l[x])
 case 'recallScene':
  if(!s.stored.scene[x])return 'empty'
  return s.names[x]&&s.names[x]===a.name?(s.recall===x?3:2):+(s.recall===x)
 case 'aim':return +all(l=>l.xy===null&&l.aim===x&&l.spread===0)
 case 'zone':return +all(l=>l.xy?.[0]===0&&l.xy[1]===[-32,-18,-10,0,20,37][x]&&l.spread===[21,16,10,14,15,12][x])
 case 'size':return 'size'+remaining(L[0].travel,x)
 case 'speed':
  if(x==='rate')return 2+s.rate
  if(!all(l=>l[x]===L[0][x]))return 'mixed'
  return L[0][x]?1+L[0][x]:'link'+s.rate
 case 'pulseTap':return s.pulse?4+s.division:0
 case 'shorten':return !s.pulse||s.division===(x===1?3:-2)?'dim':0
 case 'endPulse':return s.pulse?0:'dim'
 case 'flash':return !s.live||s.black?'dim':+s.held.includes(9)
 case 'drop':return s.pulse||s.mask?+s.held.includes(10):'dim'
 case 'look':case 'motion':case 'beat':return +all(l=>l[k]===x)
 default:return 0
 }
}
function command(s,a,time){
 const {k,x,field}=a,L=targets(s,a),v=status(s,a)
 if(v==='dim'||v==='empty')return []
 switch(k){
 case 'follow':return [['follow',+!s.follow]]
 case 'loop':return [['loop',[x,a.token]]]
 case 'loopBank':return [['loopBank',1-s.loopBank]]
 case 'loopStep':return [['loopRate',Math.max(0,Math.min(4,s.loopRate+x))]]
 case 'loopMode':return [['loopMode',1-s.loopMode]]
 case 'energy':return [['loopEnergy',s.loopEnergy<55?55:s.loopEnergy<75?75:s.loopEnergy<90?90:s.loopEnergy<100?100:55]]
 case 'nudgeGM':return [['gm',Math.max(0,Math.min(100,s.gm+x))]]
 case 'nudgeBpm':return [['bpm',s.bpm+x]]
 case 'page':return [['page',s.page===x?0:x]]
 case 'color':return [['color',x],['blend',s.side==='b'?1:0]]
 case 'pair':return [['pair',x],['blend',2]]
 case 'cycle':return [['blend',(L[0].blend+1)%5]]
 case 'toggle':return [[x,v?0:1]]
 case 'speed':return [[x,x==='rate'?2:0]]
 case 'size':return [['travel',10*remaining(L[0].travel,x)]]
 case 'step':{
  if(field==='rate')return [['rate',Math.min(5,Math.max(0,s.rate+x))]]
  const n=L[0][field]||s.rate+1
  return [[field,Math.min(6,Math.max(1,n+x))]]
 }
 case 'tap':case 'pulseTap':return [[k,time]]
 case 'stopShow':return [['stop']]
 case 'show':if(s.show===x)return [];break
 }
 return [[k,x]]
}
module.exports={status,command}

